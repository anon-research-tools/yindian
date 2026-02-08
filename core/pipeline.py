"""
处理流水线模块。

协调PDF提取、OCR、索引构建和匹配的完整流程。
该模块是引典系统的核心处理引擎，负责管理文档处理的各个阶段。

主要功能:
    - PDF页面提取：将PDF文档转换为图片
    - OCR识别：对图片进行光学字符识别
    - 索引构建：构建文本检索索引
    - 文本匹配：在古籍中查找引文

典型用法:
    >>> from core.pipeline import ProcessingPipeline
    >>> from models.project import Project
    >>> project = Project(name="测试项目", project_dir="/path/to/project")
    >>> pipeline = ProcessingPipeline(project, ocr_engine="paddle")
    >>> pipeline.add_document("/path/to/source.pdf", DocumentType.SOURCE)
    >>> pipeline.run_full_pipeline()
"""
import os
import sqlite3
import time
from typing import List, Dict, Callable, Optional, Any
from datetime import datetime
from enum import Enum
from threading import Event

from .progress_utils import format_eta, format_progress_message
from .logging_config import get_logger
from .memory_utils import MemoryManager, force_gc, log_memory_status

from models.project import Project, ProjectStatus, ProjectManager

logger = get_logger("pipeline")

# 大PDF阈值（超过此页数使用分块提取）
LARGE_PDF_THRESHOLD = 100
from models.document import Document, DocumentType, DocumentStatus, DocumentManager
from models.match_result import MatchResult, MatchResultManager

from .pdf_extractor import PDFExtractor
from .ocr_engine import OCREngine, DEFAULT_GEMINI_API_KEY
from .matcher import MultiStrategyMatcher
from .parallel_ocr import ParallelOCRProcessor, OCRTask, OCRResult as ParallelOCRResult
from .error_messages import translate_error, PDFError, OCRError, IndexBuildError, MatchError


class PipelineStage(Enum):
    """流水线处理阶段枚举。

    定义了处理流水线的各个阶段，用于跟踪和报告处理进度。

    Attributes:
        EXTRACT: PDF页面提取阶段
        OCR: 光学字符识别阶段
        INDEX: 索引构建阶段
        MATCH: 文本匹配阶段
        COMPLETE: 处理完成状态
    """
    EXTRACT = "extract"
    OCR = "ocr"
    INDEX = "index"
    MATCH = "match"
    COMPLETE = "complete"


class ProcessingPipeline:
    """处理流水线核心类。

    协调整个文档处理流程，包括PDF提取、OCR识别、索引构建和文本匹配。
    支持多种OCR引擎（PaddleOCR和Gemini），支持并行处理以提高效率。

    该类提供了完整的流水线控制，包括：
    - 进度回调：实时报告处理进度
    - 阶段回调：在阶段切换时通知
    - 取消功能：支持中途取消处理
    - 增量索引：只更新变化的文档

    Attributes:
        project: 关联的项目对象
        project_manager: 项目管理器实例
        ocr_engine_type: 使用的OCR引擎类型
        ocr_workers: OCR并行工作进程数
        match_workers: 匹配并行工作线程数
        parallel_match_threshold: 触发并行匹配的窗口数阈值
        pdf_extractor: PDF提取器实例
        ocr_engine: OCR引擎实例
        parallel_ocr: 并行OCR处理器（延迟初始化）
        matcher: 多策略匹配器（延迟初始化）
        doc_manager: 文档管理器
        match_manager: 匹配结果管理器

    Example:
        >>> project = Project(name="示例项目", project_dir="/tmp/project")
        >>> pipeline = ProcessingPipeline(project)
        >>> pipeline.set_progress_callback(lambda s, c, t, m: print(f"{s}: {c}/{t}"))
        >>> pipeline.add_document("/path/to/book.pdf", DocumentType.SOURCE)
        >>> success = pipeline.run_full_pipeline()
    """

    # Type hints for class attributes
    project: Project
    project_manager: ProjectManager
    ocr_engine_type: str
    ocr_workers: Optional[int]
    match_workers: int
    parallel_match_threshold: int
    pdf_extractor: PDFExtractor
    ocr_engine: OCREngine
    parallel_ocr: Optional[ParallelOCRProcessor]
    matcher: Optional[MultiStrategyMatcher]
    doc_manager: DocumentManager
    match_manager: MatchResultManager
    _progress_callback: Optional[Callable[[str, int, int, str], None]]
    _stage_callback: Optional[Callable[[PipelineStage], None]]
    _match_callback: Optional[Callable[[Dict[str, Any]], None]]
    _cancel_event: Event

    def __init__(
        self,
        project: Project,
        ocr_engine: str = "paddle",
        gemini_api_key: str = "",
        ocr_workers: Optional[int] = None,
        match_workers: Optional[int] = None,
        parallel_match_threshold: int = 5,
        preprocess_enabled: bool = False,
        preprocess_denoise: bool = True,
        preprocess_binarize: bool = True,
        preprocess_deskew: bool = False,
    ) -> None:
        """
        初始化流水线

        Args:
            project: 项目对象
            ocr_engine: OCR引擎类型 ("gemini" 或 "paddle")
            gemini_api_key: Gemini API密钥（仅当ocr_engine为gemini时使用）
            ocr_workers: OCR并行进程数（仅当ocr_engine为paddle时有效）
            match_workers: 匹配并行线程数（None或0表示不使用并行匹配，默认4线程）
            parallel_match_threshold: 并行匹配阈值，窗口数超过此值时使用并行匹配
            preprocess_enabled: 是否启用图像预处理
            preprocess_denoise: 是否去噪
            preprocess_binarize: 是否二值化
            preprocess_deskew: 是否倾斜校正
        """
        self.project = project
        self.project_manager = ProjectManager()
        self.ocr_engine_type = ocr_engine
        self.ocr_workers = ocr_workers
        self.match_workers = match_workers if match_workers else 4  # 默认4线程
        self.parallel_match_threshold = parallel_match_threshold

        # 初始化组件
        self.pdf_extractor = PDFExtractor(dpi=300)
        self.ocr_engine = OCREngine(
            engine=ocr_engine,
            gemini_api_key=gemini_api_key,
            preprocess=preprocess_enabled,
            preprocess_denoise=preprocess_denoise,
            preprocess_binarize=preprocess_binarize,
            preprocess_deskew=preprocess_deskew,
        )
        self.parallel_ocr = None  # 延迟初始化
        self.matcher = None  # 延迟初始化

        # 管理器
        self.doc_manager = DocumentManager(project.db_path)
        self.match_manager = MatchResultManager(project.db_path)

        # 回调
        self._progress_callback: Optional[Callable[[str, int, int, str], None]] = None
        self._stage_callback: Optional[Callable[[PipelineStage], None]] = None
        self._match_callback: Optional[Callable[[Dict], None]] = None

        # 取消标志 - 使用 threading.Event 确保线程安全
        self._cancel_event = Event()

    def set_progress_callback(self, callback: Callable[[str, int, int, str], None]) -> None:
        """设置进度回调函数。

        当处理进度更新时，会调用此回调函数通知调用方。

        Args:
            callback: 回调函数，接收四个参数：
                - stage: 当前阶段名称（"extract", "ocr", "index", "match"）
                - current: 当前已处理数量
                - total: 总数量
                - message: 详细进度消息

        Example:
            >>> def on_progress(stage, current, total, msg):
            ...     print(f"[{stage}] {current}/{total}: {msg}")
            >>> pipeline.set_progress_callback(on_progress)
        """
        self._progress_callback = callback

    def set_stage_callback(self, callback: Callable[[PipelineStage], None]) -> None:
        """设置阶段切换回调函数。

        当流水线进入新阶段时，会调用此回调函数。

        Args:
            callback: 回调函数，接收一个PipelineStage枚举值参数

        Example:
            >>> def on_stage(stage):
            ...     print(f"进入阶段: {stage.value}")
            >>> pipeline.set_stage_callback(on_stage)
        """
        self._stage_callback = callback

    def set_match_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """设置匹配结果回调函数。

        每当发现一个新的匹配时，会调用此回调函数。可用于实时预览匹配结果。

        Args:
            callback: 回调函数，接收一个包含匹配信息的字典：
                - source_text: 原书文本
                - target_text: 古籍文本
                - confidence: 置信度分数
                - source_page: 原书页码
                - target_page: 古籍页码
                - match_type: 匹配类型
        """
        self._match_callback = callback

    def cancel(self) -> None:
        """取消正在进行的处理。

        此方法是线程安全的，可以从任意线程调用。
        调用后，处理会在下一个安全检查点停止。
        """
        self._cancel_event.set()

    def is_cancelled(self) -> bool:
        """检查处理是否已被取消。

        Returns:
            如果已调用cancel()方法，返回True
        """
        return self._cancel_event.is_set()

    def _emit_progress(self, stage: str, current: int, total: int, message: str) -> None:
        """发送进度更新通知。

        Args:
            stage: 当前阶段名称
            current: 当前进度
            total: 总量
            message: 进度消息
        """
        if self._progress_callback:
            self._progress_callback(stage, current, total, message)

    def _emit_stage(self, stage: PipelineStage) -> None:
        """发送阶段变更通知。

        Args:
            stage: 新的阶段
        """
        if self._stage_callback:
            self._stage_callback(stage)

    def add_document(self, file_path: str, doc_type: DocumentType) -> Document:
        """添加PDF文档到项目。

        计算文件哈希值，获取PDF页数，并将文档信息保存到数据库。

        Args:
            file_path: PDF文件的完整路径
            doc_type: 文档类型，SOURCE表示原书（待匹配），TARGET表示古籍（匹配目标）

        Returns:
            创建的文档对象，包含分配的ID

        Raises:
            PDFError: 如果文件不存在或不是有效的PDF

        Example:
            >>> doc = pipeline.add_document("/path/to/book.pdf", DocumentType.SOURCE)
            >>> print(f"添加了{doc.page_count}页的文档")
        """
        # 计算文件哈希
        file_hash = ProjectManager.compute_file_hash(file_path)

        # 获取PDF页数
        page_count = self.pdf_extractor.get_page_count(file_path)

        # 创建文档
        doc = Document(
            type=doc_type,
            name=os.path.basename(file_path),
            path=file_path,
            file_hash=file_hash,
            page_count=page_count,
            status=DocumentStatus.PENDING,
        )

        # 保存到数据库
        doc = self.doc_manager.add_document(doc)

        return doc

    def run_extract(self) -> bool:
        """运行PDF页面提取阶段。

        将项目中所有待处理的PDF文档转换为图片，供后续OCR处理使用。
        对于大PDF（超过100页），自动使用分块提取以优化内存使用。

        处理过程：
            1. 获取所有状态为PENDING的文档
            2. 根据文档大小选择普通提取或分块提取
            3. 将页面保存为PNG/JPG图片
            4. 更新文档状态为COMPLETED

        Returns:
            处理成功返回True，被取消或失败返回False

        Raises:
            PDFError: 如果PDF提取过程中发生错误
        """
        self._cancel_event.clear()
        self._emit_stage(PipelineStage.EXTRACT)

        self.project.status = ProjectStatus.EXTRACTING
        self.project.current_step = "提取PDF页面"
        self.project_manager.save_project(self.project)

        log_memory_status("PDF提取阶段开始")

        try:
            # 获取所有待处理的文档
            all_docs = self.doc_manager.get_all_documents()
            pending_docs = [d for d in all_docs if d.status == DocumentStatus.PENDING]

            total_pages = sum(d.page_count for d in pending_docs)
            processed = 0
            start_time = time.time()

            # 初始化内存管理器
            memory_manager = MemoryManager(low_memory_threshold_mb=500, chunk_size=50)

            for doc in pending_docs:
                if self.is_cancelled():
                    return False

                # 更新文档状态
                doc.status = DocumentStatus.EXTRACTING
                self.doc_manager.update_document(doc)

                # 确定输出目录
                type_prefix = "source" if doc.type == DocumentType.SOURCE else "target"
                output_dir = os.path.join(
                    self.project.images_dir,
                    f"{type_prefix}_{doc.id}"
                )

                # 提取页面回调
                def progress_cb(current, total, msg, doc_name=doc.name, doc_pages=doc.page_count):
                    nonlocal processed
                    current_global = processed + current
                    elapsed = time.time() - start_time
                    eta = format_eta(elapsed, current_global, total_pages)
                    progress_msg = format_progress_message(doc_name, current, doc_pages, eta)
                    self._emit_progress("extract", current_global, total_pages, progress_msg)

                # 根据PDF大小选择提取方法
                if doc.page_count > LARGE_PDF_THRESHOLD:
                    # 大PDF使用分块提取
                    chunk_size = memory_manager.get_optimal_chunk_size(
                        doc.page_count, item_size_mb=3.0
                    )
                    logger.info(f"大PDF检测: {doc.name} ({doc.page_count}页), 使用分块提取, 块大小: {chunk_size}")
                    log_memory_status(f"开始提取大PDF: {doc.name}")

                    self.pdf_extractor.extract_pages_chunked(
                        doc.path,
                        output_dir,
                        chunk_size=chunk_size,
                        skip_existing=True,
                        progress_callback=progress_cb
                    )
                else:
                    # 普通PDF使用增量提取
                    self.pdf_extractor.extract_pages_incremental(
                        doc.path,
                        output_dir,
                        skip_existing=True,
                        progress_callback=progress_cb
                    )

                processed += doc.page_count

                # 更新文档状态
                doc.status = DocumentStatus.COMPLETED
                doc.processed_at = datetime.now().isoformat()
                self.doc_manager.update_document(doc)

                # 每处理完一个文档执行内存清理
                memory_manager.maybe_gc()
                log_memory_status(f"文档处理完成: {doc.name}")

            log_memory_status("PDF提取阶段完成")
            return True

        except Exception as e:
            self.project.status = ProjectStatus.ERROR
            error_msg = translate_error(e)
            self.project.current_step = f"提取失败: {error_msg}"
            self.project_manager.save_project(self.project)
            logger.error(f"PDF提取失败: {str(e)}", exc_info=True)
            raise PDFError(error_msg, original_error=e)

    def run_ocr(self) -> bool:
        """运行OCR识别阶段。

        对提取的页面图片进行光学字符识别，将识别结果保存为文本文件。
        支持顺序处理和并行处理两种模式（仅PaddleOCR支持并行）。

        识别结果包括：
            - 纯文本文件（.txt）
            - JSON格式的详细信息（包含行坐标和置信度）

        Returns:
            处理成功返回True，被取消或失败返回False

        Raises:
            OCRError: 如果OCR处理过程中发生错误
        """
        self._cancel_event.clear()
        self._emit_stage(PipelineStage.OCR)

        self.project.status = ProjectStatus.OCR_RUNNING
        self.project.current_step = "OCR识别"
        self.project_manager.save_project(self.project)

        try:
            all_docs = self.doc_manager.get_all_documents()
            total_pages = sum(d.page_count for d in all_docs)

            # 判断是否使用并行处理（仅PaddleOCR支持）
            use_parallel = (
                self.ocr_engine_type == "paddle" and
                self.ocr_workers is not None and
                self.ocr_workers > 0
            )

            if use_parallel:
                return self._run_ocr_parallel(all_docs, total_pages)
            else:
                return self._run_ocr_sequential(all_docs, total_pages)

        except Exception as e:
            self.project.status = ProjectStatus.ERROR
            error_msg = translate_error(e)
            self.project.current_step = f"OCR失败: {error_msg}"
            self.project_manager.save_project(self.project)
            logger.error(f"OCR识别失败: {str(e)}", exc_info=True)
            raise OCRError(error_msg, original_error=e)

    def _run_ocr_sequential(self, all_docs: List[Document], total_pages: int) -> bool:
        """顺序执行OCR处理。

        逐个处理文档的每一页，适用于单核环境或Gemini引擎。

        Args:
            all_docs: 要处理的文档列表
            total_pages: 总页数（用于计算进度）

        Returns:
            处理成功返回True，被取消返回False
        """
        log_memory_status("顺序OCR处理开始")
        processed = 0
        start_time = time.time()

        for doc in all_docs:
            if self.is_cancelled():
                return False

            # 图片目录
            type_prefix = "source" if doc.type == DocumentType.SOURCE else "target"
            images_dir = os.path.join(
                self.project.images_dir,
                f"{type_prefix}_{doc.id}"
            )

            # OCR输出目录
            ocr_dir = os.path.join(
                self.project.ocr_dir,
                f"{type_prefix}_{doc.id}"
            )

            if not os.path.exists(images_dir):
                continue

            # 收集图片
            image_paths = []
            for f in sorted(os.listdir(images_dir)):
                if f.endswith(('.png', '.jpg', '.jpeg')):
                    page_num = int(f.split('_')[1].split('.')[0])
                    image_paths.append((page_num, os.path.join(images_dir, f)))

            # OCR处理
            def progress_cb(current, total, msg, doc_name=doc.name, doc_pages=doc.page_count):
                nonlocal processed
                current_global = processed + current
                elapsed = time.time() - start_time
                eta = format_eta(elapsed, current_global, total_pages)
                progress_msg = format_progress_message(doc_name, current, doc_pages, eta)
                self._emit_progress("ocr", current_global, total_pages, progress_msg)

            self.ocr_engine.process_images(
                image_paths,
                ocr_dir,
                skip_existing=True,
                progress_callback=progress_cb
            )

            processed += doc.page_count

        log_memory_status("顺序OCR处理完成")
        return True

    def _run_ocr_parallel(self, all_docs: List[Document], total_pages: int) -> bool:
        """并行执行OCR处理。

        使用多进程并行处理多个页面，显著提高处理速度。
        仅PaddleOCR引擎支持此模式。

        Args:
            all_docs: 要处理的文档列表
            total_pages: 总页数（用于计算进度）

        Returns:
            处理成功返回True
        """
        log_memory_status("并行OCR处理开始")
        # 初始化并行处理器
        if self.parallel_ocr is None:
            self.parallel_ocr = ParallelOCRProcessor(num_workers=self.ocr_workers)

        # 收集所有任务
        all_tasks = []
        for doc in all_docs:
            type_prefix = "source" if doc.type == DocumentType.SOURCE else "target"
            images_dir = os.path.join(
                self.project.images_dir,
                f"{type_prefix}_{doc.id}"
            )
            ocr_dir = os.path.join(
                self.project.ocr_dir,
                f"{type_prefix}_{doc.id}"
            )

            if not os.path.exists(images_dir):
                continue

            for f in sorted(os.listdir(images_dir)):
                if f.endswith(('.png', '.jpg', '.jpeg')):
                    page_num = int(f.split('_')[1].split('.')[0])
                    all_tasks.append(OCRTask(
                        image_path=os.path.join(images_dir, f),
                        page_num=page_num,
                        doc_name=doc.name,
                        output_dir=ocr_dir
                    ))

        if not all_tasks:
            return True

        # 进度跟踪
        processed_count = [0]  # 使用列表以便在闭包中修改
        skipped_count = [0]
        start_time = time.time()

        def progress_callback(result: ParallelOCRResult):
            processed_count[0] += 1
            elapsed = time.time() - start_time
            eta = format_eta(elapsed, processed_count[0], len(all_tasks))

            if result.skipped:
                skipped_count[0] += 1
                extra = f"跳过: {result.skip_reason}"
            elif result.success:
                extra = "完成"
            else:
                extra = f"失败: {result.error}"

            progress_msg = format_progress_message(
                result.doc_name, result.page_num, len(all_tasks), eta, extra
            )
            self._emit_progress("ocr", processed_count[0], len(all_tasks), progress_msg)

        # 执行并行处理
        self._emit_progress("ocr", 0, len(all_tasks),
                          f"启动并行OCR（{self.ocr_workers}进程）...")

        results = self.parallel_ocr.process_pages(
            all_tasks,
            progress_callback=progress_callback,
            skip_existing=True
        )

        # 统计结果
        success_count = sum(1 for r in results if r.success and not r.skipped)
        fail_count = sum(1 for r in results if not r.success)

        self._emit_progress(
            "ocr", len(all_tasks), len(all_tasks),
            f"OCR完成: {success_count}成功, {skipped_count[0]}跳过, {fail_count}失败"
        )

        log_memory_status("并行OCR处理完成")
        return True

    def run_index(self, incremental: bool = False) -> bool:
        """运行索引构建阶段。

        为古籍文本构建Whoosh全文索引和SimHash相似度索引。
        支持完整重建和增量更新两种模式。

        Args:
            incremental: 如果为True，只更新有变化的文档；
                        如果为False，清空旧索引并完整重建

        Returns:
            处理成功返回True，被取消或失败返回False

        Raises:
            IndexBuildError: 如果索引构建过程中发生错误
        """
        self._cancel_event.clear()
        self._emit_stage(PipelineStage.INDEX)

        self.project.status = ProjectStatus.INDEXING
        self.project.current_step = "构建索引"
        self.project_manager.save_project(self.project)

        log_memory_status("索引构建阶段开始")

        try:
            # 初始化匹配器
            self.matcher = MultiStrategyMatcher(
                self.project.index_dir,
                use_simhash=True,
                whoosh_weight=self.project.whoosh_weight,
                simhash_weight=self.project.simhash_weight,
                high_threshold=self.project.high_threshold,
                medium_threshold=self.project.medium_threshold,
                low_threshold=self.project.low_threshold
            )

            if incremental:
                return self._run_index_incremental()
            else:
                return self._run_index_full()

        except Exception as e:
            self.project.status = ProjectStatus.ERROR
            error_msg = translate_error(e)
            self.project.current_step = f"索引失败: {error_msg}"
            self.project_manager.save_project(self.project)
            logger.error(f"索引构建失败: {str(e)}", exc_info=True)
            raise IndexBuildError(error_msg, original_error=e)

    def _run_index_full(self) -> bool:
        """完整重建所有索引。

        清空现有索引，从所有古籍文档重新构建索引。
        适用于首次构建或需要完全刷新的场景。

        Returns:
            处理成功返回True，被取消返回False
        """
        # 清空旧索引
        self.matcher.clear_indexes()

        # 收集古籍文本（目标文档）
        target_docs = self.doc_manager.get_target_documents()
        docs_data = []

        for doc in target_docs:
            if self.is_cancelled():
                return False

            ocr_dir = os.path.join(self.project.ocr_dir, f"target_{doc.id}")

            if not os.path.exists(ocr_dir):
                continue

            for f in sorted(os.listdir(ocr_dir)):
                if f.endswith('.txt'):
                    page_num = int(f.split('_')[1].split('.')[0])
                    txt_path = os.path.join(ocr_dir, f)

                    with open(txt_path, 'r', encoding='utf-8') as fp:
                        text = fp.read()

                    docs_data.append({
                        'pdf_id': doc.id,
                        'page': page_num,
                        'text': text,
                    })

        # 构建索引
        def progress_cb(current, total, msg):
            self._emit_progress("index", current, total, msg)

        stats = self.matcher.build_indexes(
            docs_data,
            window_size=self.project.window_size,
            stride=self.project.stride,
            progress_callback=progress_cb
        )

        # 保存文档哈希到元数据
        target_docs = self.doc_manager.get_target_documents()
        current_hashes = {doc.id: doc.file_hash for doc in target_docs if doc.file_hash}
        self.project_manager.save_indexed_document_hashes(self.project, current_hashes)

        log_memory_status("索引构建阶段完成")
        return True

    def _run_index_incremental(self) -> bool:
        """增量更新索引。

        仅处理新增、修改和删除的文档，避免重复处理未变化的文档。
        通过比较文件哈希值来检测变化。

        Returns:
            处理成功返回True，被取消返回False
        """
        # 获取变更的文档
        changes = self.project_manager.get_changed_documents(self.project)
        added_ids = changes['added']
        modified_ids = changes['modified']
        deleted_ids = changes['deleted']

        total_changes = len(added_ids) + len(modified_ids) + len(deleted_ids)

        if total_changes == 0:
            self._emit_progress("index", 1, 1, "索引已是最新，无需更新")
            log_memory_status("增量索引: 无变更")
            return True

        logger.info(f"增量索引: {len(added_ids)}新增, {len(modified_ids)}修改, {len(deleted_ids)}删除")
        self._emit_progress("index", 0, total_changes,
                          f"增量更新: {len(added_ids)}新增, {len(modified_ids)}修改, {len(deleted_ids)}删除")

        # 加载现有索引
        self.matcher.load_indexes()

        processed = 0

        # 处理删除的文档
        for doc_id in deleted_ids:
            if self.is_cancelled():
                return False

            self._emit_progress("index", processed, total_changes, f"删除文档 {doc_id} 的索引...")
            stats = self.matcher.delete_document(doc_id)
            logger.info(f"删除文档 {doc_id}: Whoosh={stats['whoosh']}, SimHash={stats['simhash']}")

            # 从元数据中移除
            self.project_manager.remove_indexed_document_hash(self.project, doc_id)
            processed += 1

        # 处理修改的文档（先删除再添加）
        for doc_id in modified_ids:
            if self.is_cancelled():
                return False

            doc = self.doc_manager.get_document(doc_id)
            if not doc:
                continue

            self._emit_progress("index", processed, total_changes, f"更新文档: {doc.name}...")

            # 删除旧索引
            self.matcher.delete_document(doc_id)

            # 添加新索引
            self._index_document(doc)

            # 更新元数据
            self.project_manager.update_indexed_document_hash(self.project, doc_id, doc.file_hash)
            processed += 1

        # 处理新增的文档
        for doc_id in added_ids:
            if self.is_cancelled():
                return False

            doc = self.doc_manager.get_document(doc_id)
            if not doc or doc.type != DocumentType.TARGET:
                continue

            self._emit_progress("index", processed, total_changes, f"索引新文档: {doc.name}...")

            # 添加索引
            self._index_document(doc)

            # 更新元数据
            self.project_manager.update_indexed_document_hash(self.project, doc_id, doc.file_hash)
            processed += 1

        # 保存SimHash索引
        self.matcher.save_indexes()

        self._emit_progress("index", total_changes, total_changes, "增量索引更新完成")
        log_memory_status("增量索引构建完成")
        return True

    def _index_document(self, doc: Document) -> Dict[str, int]:
        """
        为单个文档构建索引

        Args:
            doc: 文档对象

        Returns:
            索引统计
        """
        ocr_dir = os.path.join(self.project.ocr_dir, f"target_{doc.id}")

        if not os.path.exists(ocr_dir):
            return {'whoosh': 0, 'simhash': 0}

        pages_data = []
        for f in sorted(os.listdir(ocr_dir)):
            if f.endswith('.txt'):
                page_num = int(f.split('_')[1].split('.')[0])
                txt_path = os.path.join(ocr_dir, f)

                with open(txt_path, 'r', encoding='utf-8') as fp:
                    text = fp.read()

                pages_data.append({
                    'page': page_num,
                    'text': text,
                })

        if not pages_data:
            return {'whoosh': 0, 'simhash': 0}

        return self.matcher.add_document_pages(
            doc.id,
            pages_data,
            window_size=self.project.window_size,
            stride=self.project.stride
        )

    def check_index_status(self) -> Dict[str, Any]:
        """
        检查索引状态，确定是否需要更新

        Returns:
            包含索引状态信息的字典:
            - needs_update: 是否需要更新
            - added: 新增文档数
            - modified: 修改文档数
            - deleted: 删除文档数
            - has_existing_index: 是否存在现有索引
        """
        changes = self.project_manager.get_changed_documents(self.project)
        indexed_hashes = self.project_manager.get_indexed_document_hashes(self.project)

        return {
            'needs_update': len(changes['added']) > 0 or len(changes['modified']) > 0 or len(changes['deleted']) > 0,
            'added': len(changes['added']),
            'modified': len(changes['modified']),
            'deleted': len(changes['deleted']),
            'has_existing_index': len(indexed_hashes) > 0,
        }

    def run_match(self) -> bool:
        """运行文本匹配阶段。

        使用滑动窗口方法从原书文本中提取片段，在古籍索引中搜索相似内容。
        支持顺序匹配和并行匹配两种模式。

        匹配过程：
            1. 遍历原书的每一页OCR文本
            2. 使用滑动窗口切分文本
            3. 在索引中搜索每个窗口
            4. 合并和去重结果
            5. 保存到数据库

        Returns:
            处理成功返回True，被取消或失败返回False

        Raises:
            MatchError: 如果匹配过程中发生错误
        """
        self._cancel_event.clear()
        self._emit_stage(PipelineStage.MATCH)

        self.project.status = ProjectStatus.MATCHING
        self.project.current_step = "文本匹配"
        self.project_manager.save_project(self.project)

        log_memory_status("文本匹配阶段开始")

        try:
            # 确保匹配器已初始化
            if self.matcher is None:
                self.matcher = MultiStrategyMatcher(
                    self.project.index_dir,
                    use_simhash=True,
                    whoosh_weight=self.project.whoosh_weight,
                    simhash_weight=self.project.simhash_weight,
                    high_threshold=self.project.high_threshold,
                    medium_threshold=self.project.medium_threshold,
                    low_threshold=self.project.low_threshold
                )
                self.matcher.load_indexes()

            # 清空旧匹配结果
            self.match_manager.clear_matches()

            # 获取原书文档
            source_docs = self.doc_manager.get_source_documents()
            total_pages = sum(d.page_count for d in source_docs)
            processed = 0
            start_time = time.time()

            all_matches = []

            for source_doc in source_docs:
                if self.is_cancelled():
                    return False

                ocr_dir = os.path.join(self.project.ocr_dir, f"source_{source_doc.id}")

                if not os.path.exists(ocr_dir):
                    continue

                # 处理每一页
                for f in sorted(os.listdir(ocr_dir)):
                    if self.is_cancelled():
                        return False

                    if not f.endswith('.txt'):
                        continue

                    page_num = int(f.split('_')[1].split('.')[0])
                    txt_path = os.path.join(ocr_dir, f)

                    with open(txt_path, 'r', encoding='utf-8') as fp:
                        source_text = fp.read()

                    # 计算窗口数量以决定是否使用并行匹配
                    content_len = len(''.join(source_text.split()))
                    window_count = max(1, (content_len - self.project.window_size + 1) // self.project.stride + 1)
                    use_parallel = (
                        self.match_workers > 1 and
                        window_count > self.parallel_match_threshold
                    )

                    # 匹配（根据窗口数量选择顺序或并行）
                    if use_parallel:
                        matches = self.matcher.match_source_text_parallel(
                            source_text,
                            page_num,
                            window_size=self.project.window_size,
                            stride=self.project.stride,
                            min_overlap=self.project.min_overlap,
                            max_workers=self.match_workers
                        )
                    else:
                        matches = self.matcher.match_source_text(
                            source_text,
                            page_num,
                            window_size=self.project.window_size,
                            stride=self.project.stride,
                            min_overlap=self.project.min_overlap
                        )

                    # 转换为数据模型
                    for m in matches:
                        match_result = MatchResult(
                            source_doc_id=source_doc.id,
                            source_page=m.source_page,
                            source_start=m.source_start,
                            source_end=m.source_end,
                            source_text=m.source_text,
                            target_doc_id=m.target_pdf_id,
                            target_page=m.target_page,
                            target_text=m.target_text,
                            confidence=m.confidence,
                            match_type=m.match_type,
                            scores=m.scores,
                        )
                        all_matches.append(match_result)

                        # 发送匹配回调（用于实时预览）
                        if self._match_callback:
                            self._match_callback({
                                'source_text': m.source_text,
                                'target_text': m.target_text,
                                'confidence': m.confidence,
                                'source_page': m.source_page,
                                'target_page': m.target_page,
                                'match_type': m.match_type,
                            })

                        # 周期性批量提交以避免内存问题
                        if len(all_matches) >= 500:
                            self.match_manager.add_matches_batch(all_matches)
                            all_matches = []

                    processed += 1
                    elapsed = time.time() - start_time
                    eta = format_eta(elapsed, processed, total_pages)
                    progress_msg = format_progress_message(
                        source_doc.name, page_num, source_doc.page_count, eta
                    )
                    self._emit_progress("match", processed, total_pages, progress_msg)

            # 保存剩余的匹配结果
            if all_matches:
                self.match_manager.add_matches_batch(all_matches)

            # 更新统计（使用项目的阈值设置）
            stats = self.match_manager.get_match_statistics(
                high_threshold=self.project.high_threshold,
                medium_threshold=self.project.medium_threshold,
                low_threshold=self.project.low_threshold
            )
            self.project.total_matches = stats['total']
            self.project.high_confidence_count = stats['high_confidence']
            self.project.medium_confidence_count = stats['medium_confidence']
            self.project.low_confidence_count = stats['low_confidence']

            log_memory_status("文本匹配阶段完成")
            return True

        except Exception as e:
            self.project.status = ProjectStatus.ERROR
            error_msg = translate_error(e)
            self.project.current_step = f"匹配失败: {error_msg}"
            self.project_manager.save_project(self.project)
            logger.error(f"文本匹配失败: {str(e)}", exc_info=True)
            raise MatchError(error_msg, original_error=e)

    def _should_reset_document(self, doc: Document) -> bool:
        """
        检查文档是否需要重置状态

        重置条件：
        1. 文档处于中间状态（EXTRACTING 等），说明上次处理中断
        2. 文档标记为已完成但缓存文件不存在

        Args:
            doc: 文档对象

        Returns:
            是否需要重置
        """
        # 如果文档是 PENDING 状态，不需要重置（已经准备好处理）
        if doc.status == DocumentStatus.PENDING:
            return False

        # 如果文档处于中间状态（非 PENDING 且非 COMPLETED），强制重置
        # 这处理了上次处理中断的情况
        if doc.status != DocumentStatus.COMPLETED:
            logger.debug(f"文档 {doc.name} 处于中间状态 {doc.status.value}，需要重置")
            return True

        # 对于 COMPLETED 状态，检查缓存文件是否存在
        type_prefix = "source" if doc.type == DocumentType.SOURCE else "target"
        images_dir = os.path.join(
            self.project.images_dir,
            f"{type_prefix}_{doc.id}"
        )
        ocr_dir = os.path.join(
            self.project.ocr_dir,
            f"{type_prefix}_{doc.id}"
        )

        # 如果图片目录不存在或为空，需要重置
        if not os.path.exists(images_dir):
            logger.debug(f"文档 {doc.name} 图片目录不存在，需要重置")
            return True

        images_exist = any(
            f.endswith(('.png', '.jpg', '.jpeg'))
            for f in os.listdir(images_dir)
        ) if os.path.isdir(images_dir) else False

        if not images_exist:
            logger.debug(f"文档 {doc.name} 图片文件不存在，需要重置")
            return True

        # 如果 OCR 目录不存在或为空，需要重置
        if not os.path.exists(ocr_dir):
            logger.debug(f"文档 {doc.name} OCR目录不存在，需要重置")
            return True

        ocr_exist = any(
            f.endswith('.txt')
            for f in os.listdir(ocr_dir)
        ) if os.path.isdir(ocr_dir) else False

        if not ocr_exist:
            logger.debug(f"文档 {doc.name} OCR文件不存在，需要重置")
            return True

        # 缓存完整，不需要重置
        logger.debug(f"文档 {doc.name} 缓存完整，跳过重新处理")
        return False

    def run_full_pipeline(self) -> bool:
        """运行完整处理流水线。

        依次执行提取、OCR、索引构建和匹配四个阶段。
        每个阶段完成后会检查取消状态。

        Returns:
            所有阶段成功完成返回True，任一阶段失败或被取消返回False

        Raises:
            PDFError: PDF提取阶段发生错误
            OCRError: OCR识别阶段发生错误
            IndexBuildError: 索引构建阶段发生错误
            MatchError: 文本匹配阶段发生错误
        """
        self._cancel_event.clear()

        # 获取所有文档
        all_docs = self.doc_manager.get_all_documents()

        if not all_docs:
            logger.warning("没有文档需要处理")
            return False

        # 重置所有文档状态为 PENDING，确保重新处理
        # 注意：这会导致每次都完整重跑，但能确保正确性
        # TODO: 未来可以实现真正的增量处理（检查缓存文件是否存在）
        logger.info(f"重置 {len(all_docs)} 个文档状态为 PENDING")
        for doc in all_docs:
            if doc.status != DocumentStatus.PENDING:
                doc.status = DocumentStatus.PENDING
                doc.processed_at = ""
                self.doc_manager.update_document(doc)

        # 计算总页数
        self.project.total_pages = sum(d.page_count for d in all_docs)
        self.project_manager.save_project(self.project)

        # 阶段1: 提取
        if not self.run_extract():
            return False

        if self.is_cancelled():
            return False

        # 阶段2: OCR
        if not self.run_ocr():
            return False

        if self.is_cancelled():
            return False

        # 阶段3: 索引
        if not self.run_index():
            return False

        if self.is_cancelled():
            return False

        # 阶段4: 匹配
        if not self.run_match():
            return False

        # 完成
        self._emit_stage(PipelineStage.COMPLETE)
        self.project.status = ProjectStatus.COMPLETED
        self.project.current_step = "处理完成"
        self.project_manager.save_project(self.project)

        return True

    def get_progress_info(self) -> Dict[str, Any]:
        """获取当前处理进度信息。

        Returns:
            包含以下字段的字典：
            - status: 项目状态值
            - current_step: 当前步骤描述
            - total_pages: 总页数
            - processed_pages: 已处理页数
            - progress: 进度百分比
        """
        return {
            'status': self.project.status.value,
            'current_step': self.project.current_step,
            'total_pages': self.project.total_pages,
            'processed_pages': self.project.processed_pages,
            'progress': self.project.progress,
        }
