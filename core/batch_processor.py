"""
批量处理模块
支持多本书籍的排队处理
"""
from typing import List, Dict, Callable, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from threading import Thread, Event
from queue import Queue

from .logging_config import get_logger
from .pipeline import ProcessingPipeline, PipelineStage
from models.project import Project, ProjectManager
from models.document import DocumentType

logger = get_logger("batch_processor")


class BatchItemStatus(Enum):
    """批处理项状态"""
    PENDING = "pending"       # 等待处理
    PROCESSING = "processing"  # 正在处理
    COMPLETED = "completed"    # 完成
    FAILED = "failed"         # 失败
    CANCELLED = "cancelled"   # 已取消


@dataclass
class BatchItem:
    """批处理项"""
    id: int
    project: Project
    source_file: str
    target_files: List[str]
    status: BatchItemStatus = BatchItemStatus.PENDING
    progress: float = 0.0
    current_stage: str = ""
    error_message: str = ""
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    # 统计信息
    total_matches: int = 0
    high_confidence_count: int = 0
    medium_confidence_count: int = 0
    low_confidence_count: int = 0

    @property
    def display_name(self) -> str:
        """显示名称"""
        return self.project.name

    @property
    def status_text(self) -> str:
        """状态文本"""
        status_map = {
            BatchItemStatus.PENDING: "等待中",
            BatchItemStatus.PROCESSING: "处理中",
            BatchItemStatus.COMPLETED: "已完成",
            BatchItemStatus.FAILED: "失败",
            BatchItemStatus.CANCELLED: "已取消",
        }
        return status_map.get(self.status, "未知")

    @property
    def duration_text(self) -> str:
        """处理时长文本"""
        if not self.started_at:
            return ""

        start = datetime.fromisoformat(self.started_at)
        end = datetime.fromisoformat(self.completed_at) if self.completed_at else datetime.now()

        duration = (end - start).total_seconds()
        if duration < 60:
            return f"{int(duration)}秒"
        elif duration < 3600:
            minutes = int(duration // 60)
            seconds = int(duration % 60)
            return f"{minutes}分{seconds}秒"
        else:
            hours = int(duration // 3600)
            minutes = int((duration % 3600) // 60)
            return f"{hours}时{minutes}分"


class BatchProcessor:
    """批量处理器"""

    def __init__(
        self,
        ocr_engine: str = "paddle",
        gemini_api_key: str = "",
        ocr_workers: int = 4
    ):
        self.ocr_engine = ocr_engine
        self.gemini_api_key = gemini_api_key
        self.ocr_workers = ocr_workers

        self._items: List[BatchItem] = []
        self._current_index = 0
        self._is_running = False
        self._cancel_event = Event()
        self._thread: Optional[Thread] = None

        # Callbacks
        self._progress_callback: Optional[Callable[[int, int, BatchItem], None]] = None
        self._item_complete_callback: Optional[Callable[[BatchItem], None]] = None
        self._batch_complete_callback: Optional[Callable[[List[BatchItem]], None]] = None
        self._item_progress_callback: Optional[Callable[[BatchItem, str, int, int, str], None]] = None

    def set_progress_callback(self, callback: Callable[[int, int, BatchItem], None]):
        """设置进度回调 (当前项索引, 总项数, 当前项)"""
        self._progress_callback = callback

    def set_item_progress_callback(self, callback: Callable[[BatchItem, str, int, int, str], None]):
        """设置单项进度回调 (当前项, 阶段, 当前, 总数, 消息)"""
        self._item_progress_callback = callback

    def set_item_complete_callback(self, callback: Callable[[BatchItem], None]):
        """设置单项完成回调"""
        self._item_complete_callback = callback

    def set_batch_complete_callback(self, callback: Callable[[List[BatchItem]], None]):
        """设置批次完成回调"""
        self._batch_complete_callback = callback

    def add_item(
        self,
        project: Project,
        source_file: str,
        target_files: List[str]
    ) -> BatchItem:
        """添加批处理项"""
        item = BatchItem(
            id=len(self._items) + 1,
            project=project,
            source_file=source_file,
            target_files=target_files
        )
        self._items.append(item)
        logger.info(f"添加批处理项: {project.name}")
        return item

    def remove_item(self, item_id: int) -> bool:
        """移除批处理项"""
        if self._is_running:
            logger.warning("无法在处理过程中移除项目")
            return False

        original_count = len(self._items)
        self._items = [i for i in self._items if i.id != item_id]
        removed = len(self._items) < original_count

        if removed:
            logger.info(f"移除批处理项: {item_id}")

        return removed

    def move_item_up(self, item_id: int) -> bool:
        """将项目上移"""
        if self._is_running:
            return False

        for i, item in enumerate(self._items):
            if item.id == item_id and i > 0:
                self._items[i], self._items[i-1] = self._items[i-1], self._items[i]
                return True
        return False

    def move_item_down(self, item_id: int) -> bool:
        """将项目下移"""
        if self._is_running:
            return False

        for i, item in enumerate(self._items):
            if item.id == item_id and i < len(self._items) - 1:
                self._items[i], self._items[i+1] = self._items[i+1], self._items[i]
                return True
        return False

    def clear(self):
        """清空队列"""
        if self._is_running:
            raise RuntimeError("无法在处理过程中清空队列")
        self._items.clear()
        self._current_index = 0
        logger.info("批处理队列已清空")

    def start(self):
        """开始批量处理"""
        if self._is_running:
            logger.warning("批量处理已在运行中")
            return

        if not self._items:
            logger.warning("批处理队列为空")
            return

        # 重置待处理项的状态
        for item in self._items:
            if item.status != BatchItemStatus.COMPLETED:
                item.status = BatchItemStatus.PENDING
                item.progress = 0.0
                item.current_stage = ""
                item.error_message = ""

        self._is_running = True
        self._cancel_event.clear()
        self._thread = Thread(target=self._run, daemon=True)
        self._thread.start()
        logger.info(f"开始批量处理，共 {len(self._items)} 项")

    def cancel(self):
        """取消处理"""
        logger.info("请求取消批量处理")
        self._cancel_event.set()

    def is_running(self) -> bool:
        """是否正在处理"""
        return self._is_running

    def get_items(self) -> List[BatchItem]:
        """获取所有项"""
        return self._items.copy()

    def get_current_item(self) -> Optional[BatchItem]:
        """获取当前处理项"""
        if 0 <= self._current_index < len(self._items):
            return self._items[self._current_index]
        return None

    def get_statistics(self) -> Dict:
        """获取统计信息"""
        return {
            "total": len(self._items),
            "completed": sum(1 for i in self._items if i.status == BatchItemStatus.COMPLETED),
            "failed": sum(1 for i in self._items if i.status == BatchItemStatus.FAILED),
            "pending": sum(1 for i in self._items if i.status == BatchItemStatus.PENDING),
            "cancelled": sum(1 for i in self._items if i.status == BatchItemStatus.CANCELLED),
            "current_index": self._current_index,
            "total_matches": sum(i.total_matches for i in self._items),
            "high_confidence": sum(i.high_confidence_count for i in self._items),
            "medium_confidence": sum(i.medium_confidence_count for i in self._items),
        }

    def _run(self):
        """处理线程"""
        try:
            for idx, item in enumerate(self._items):
                # 跳过已完成的项目
                if item.status == BatchItemStatus.COMPLETED:
                    continue

                if self._cancel_event.is_set():
                    item.status = BatchItemStatus.CANCELLED
                    continue

                self._current_index = idx
                item.status = BatchItemStatus.PROCESSING
                item.started_at = datetime.now().isoformat()

                if self._progress_callback:
                    self._progress_callback(idx, len(self._items), item)

                try:
                    self._process_item(item)
                    item.status = BatchItemStatus.COMPLETED
                    item.progress = 100.0

                    # 从项目获取统计信息
                    project_manager = ProjectManager()
                    updated_project = project_manager.load_project(item.project.project_dir)
                    if updated_project:
                        item.total_matches = updated_project.total_matches
                        item.high_confidence_count = updated_project.high_confidence_count
                        item.medium_confidence_count = updated_project.medium_confidence_count
                        item.low_confidence_count = updated_project.low_confidence_count

                    logger.info(f"批处理项完成: {item.project.name}")

                except Exception as e:
                    logger.error(f"处理失败: {item.project.name} - {e}")
                    item.status = BatchItemStatus.FAILED
                    item.error_message = str(e)

                item.completed_at = datetime.now().isoformat()

                if self._item_complete_callback:
                    self._item_complete_callback(item)

        finally:
            self._is_running = False
            logger.info("批量处理完成")

            if self._batch_complete_callback:
                self._batch_complete_callback(self._items)

    def _process_item(self, item: BatchItem):
        """处理单个项"""
        pipeline = ProcessingPipeline(
            item.project,
            ocr_engine=self.ocr_engine,
            gemini_api_key=self.gemini_api_key,
            ocr_workers=self.ocr_workers
        )

        # Progress tracking
        def on_progress(stage, current, total, message):
            if total > 0:
                item.progress = current / total * 100
            item.current_stage = f"{stage}: {message}"

            if self._item_progress_callback:
                self._item_progress_callback(item, stage, current, total, message)

            if self._progress_callback:
                self._progress_callback(self._current_index, len(self._items), item)

        pipeline.set_progress_callback(on_progress)

        # Add documents
        pipeline.add_document(item.source_file, DocumentType.SOURCE)
        for target_file in item.target_files:
            pipeline.add_document(target_file, DocumentType.TARGET)

        # Run full pipeline
        pipeline.run_full_pipeline()


class BatchProcessorBuilder:
    """批处理器构建器 - 便于创建和配置批处理任务"""

    def __init__(self):
        self._ocr_engine = "paddle"
        self._gemini_api_key = ""
        self._ocr_workers = 4
        self._items: List[Dict] = []

    def set_ocr_engine(self, engine: str, api_key: str = "") -> "BatchProcessorBuilder":
        """设置OCR引擎"""
        self._ocr_engine = engine
        self._gemini_api_key = api_key
        return self

    def set_ocr_workers(self, workers: int) -> "BatchProcessorBuilder":
        """设置OCR并行数"""
        self._ocr_workers = workers
        return self

    def add_book(
        self,
        project_name: str,
        source_file: str,
        target_files: List[str]
    ) -> "BatchProcessorBuilder":
        """添加一本书的处理任务"""
        self._items.append({
            "project_name": project_name,
            "source_file": source_file,
            "target_files": target_files
        })
        return self

    def build(self) -> BatchProcessor:
        """构建批处理器"""
        processor = BatchProcessor(
            ocr_engine=self._ocr_engine,
            gemini_api_key=self._gemini_api_key,
            ocr_workers=self._ocr_workers
        )

        project_manager = ProjectManager()

        for item_data in self._items:
            # 创建项目
            project = project_manager.create_project(item_data["project_name"])

            # 添加批处理项
            processor.add_item(
                project=project,
                source_file=item_data["source_file"],
                target_files=item_data["target_files"]
            )

        return processor
