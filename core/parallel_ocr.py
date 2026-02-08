"""
多进程并行OCR处理器
使用 multiprocessing.Pool 并行处理OCR任务，提升处理速度2-4倍
"""
import os
import json
import logging
import multiprocessing as mp
from typing import List, Callable, Optional
from dataclasses import dataclass, asdict

# Note: In multiprocessing contexts, we use the standard logging module directly
# to avoid circular imports. The main process should have called init_default_logging()
logger = logging.getLogger("yindian.parallel_ocr")

# 导入缓存版本控制常量
from .ocr_engine import OCR_CACHE_VERSION, MIN_OCR_CONFIDENCE


@dataclass
class OCRTask:
    """单个OCR任务"""
    image_path: str
    page_num: int
    doc_name: str
    output_dir: str


@dataclass
class OCRResult:
    """OCR结果"""
    image_path: str
    page_num: int
    doc_name: str
    text: str
    lines: list
    success: bool
    error: Optional[str] = None
    skipped: bool = False
    skip_reason: Optional[str] = None

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "page": self.page_num,
            "success": self.success,
            "text_length": len(self.text),
            "source": "paddle_ocr",
            "error": self.error or "",
            "lines": self.lines,
            "skipped": self.skipped,
            "skip_reason": self.skip_reason,
            # 缓存版本控制
            "cache_version": OCR_CACHE_VERSION,
        }


def _is_cache_valid(data: dict) -> bool:
    """
    检查缓存是否有效

    Args:
        data: 从 JSON 文件读取的数据

    Returns:
        True 如果缓存有效，False 如果需要重新处理
    """
    # 1. 检查版本号
    cache_version = data.get("cache_version", 0)
    if cache_version != OCR_CACHE_VERSION:
        logger.debug(f"缓存版本不匹配: {cache_version} != {OCR_CACHE_VERSION}")
        return False

    # 2. 检查结果质量
    if data.get("success", False):
        lines = data.get("lines", [])
        if lines:
            # 计算平均置信度
            confidences = [l.get("confidence", 0) for l in lines if l.get("confidence", 0) > 0]
            if confidences:
                avg_conf = sum(confidences) / len(confidences)
                if avg_conf < MIN_OCR_CONFIDENCE:
                    logger.debug(f"OCR 质量过低: 平均置信度 {avg_conf:.2f} < {MIN_OCR_CONFIDENCE}")
                    return False

    return True


# 全局变量用于工作进程
_ocr_engine = None
_smart_strategy = None
_init_error = None  # 存储初始化错误


def _init_worker():
    """工作进程初始化函数 - 每个进程独立初始化PaddleOCR"""
    global _ocr_engine, _smart_strategy, _init_error

    _init_error = None
    _ocr_engine = None

    try:
        from paddleocr import PaddleOCR

        # 更稳健的版本检测
        try:
            import paddleocr
            version = getattr(paddleocr, '__version__', '2.0.0')
        except Exception:
            version = '2.0.0'

        is_v3 = version.startswith('3.')

        try:
            if is_v3:
                _ocr_engine = PaddleOCR(
                    lang='ch',
                    ocr_version='PP-OCRv4',
                    use_doc_orientation_classify=False,
                    use_doc_unwarping=False,
                    use_textline_orientation=True,
                )
            else:
                _ocr_engine = PaddleOCR(
                    lang='ch',
                    ocr_version='PP-OCRv4',
                    use_doc_orientation_classify=False,
                    use_doc_unwarping=False,
                    use_textline_orientation=True,
                    show_log=False,
                )
        except TypeError:
            # 如果参数不支持，尝试简化版本
            _ocr_engine = PaddleOCR(
                lang='ch',
                use_textline_orientation=True,
            )

        # 初始化智能策略
        try:
            from core.smart_ocr import SmartOCRStrategy
            _smart_strategy = SmartOCRStrategy()
        except ImportError:
            _smart_strategy = None

    except Exception as e:
        _init_error = str(e)
        _ocr_engine = None


def _process_single_page(task: OCRTask) -> OCRResult:
    """处理单个页面 - 在工作进程中执行"""
    global _ocr_engine, _smart_strategy, _init_error

    # 检查是否初始化失败
    if _ocr_engine is None:
        return OCRResult(
            image_path=task.image_path,
            page_num=task.page_num,
            doc_name=task.doc_name,
            text="",
            lines=[],
            success=False,
            error=f"OCR引擎初始化失败: {_init_error or '未知错误'}"
        )

    try:
        # 智能跳过检测
        if _smart_strategy:
            should_skip, reason = _smart_strategy.should_skip_page(task.image_path)
            if should_skip:
                return OCRResult(
                    image_path=task.image_path,
                    page_num=task.page_num,
                    doc_name=task.doc_name,
                    text="",
                    lines=[],
                    success=True,
                    skipped=True,
                    skip_reason=reason
                )

        # 尝试使用新版API (PaddleOCR 3.x)
        if hasattr(_ocr_engine, 'predict'):
            # PaddleOCR 3.x 有 4000 像素的硬编码限制，超过会导致 OCR 检测失败
            # 需要预先缩放大图片到 2800 像素以内
            actual_path = task.image_path
            temp_resized = None

            try:
                from PIL import Image
                import tempfile

                MAX_SIDE = 2800
                img = Image.open(task.image_path)
                width, height = img.size
                max_dim = max(width, height)

                if max_dim > MAX_SIDE:
                    scale = MAX_SIDE / max_dim
                    new_width = int(width * scale)
                    new_height = int(height * scale)
                    logger.info(f"[{task.doc_name}] 第{task.page_num}页图片尺寸 {width}x{height} 超过 {MAX_SIDE}，缩放到 {new_width}x{new_height}")

                    img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    temp_resized = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
                    temp_resized.close()
                    img_resized.save(temp_resized.name, 'PNG')
                    actual_path = temp_resized.name

                img.close()
            except Exception as e:
                logger.warning(f"[{task.doc_name}] 第{task.page_num}页图片尺寸检查失败，使用原图: {e}")

            try:
                result = _ocr_engine.predict(actual_path)
            finally:
                # 清理临时文件
                if temp_resized:
                    try:
                        os.unlink(temp_resized.name)
                    except Exception:
                        pass

            if result is None or len(result) == 0:
                return OCRResult(
                    image_path=task.image_path,
                    page_num=task.page_num,
                    doc_name=task.doc_name,
                    text="",
                    lines=[],
                    success=False,
                    error="No text detected"
                )

            page_result = result[0]
            if not isinstance(page_result, dict):
                return OCRResult(
                    image_path=task.image_path,
                    page_num=task.page_num,
                    doc_name=task.doc_name,
                    text="",
                    lines=[],
                    success=False,
                    error=f"Unexpected result format: {type(page_result)}"
                )

            texts = page_result.get('rec_texts', [])
            scores = page_result.get('rec_scores', [])
            polys = page_result.get('dt_polys', [])
            rec_boxes = page_result.get('rec_boxes', [])

            if not texts:
                return OCRResult(
                    image_path=task.image_path,
                    page_num=task.page_num,
                    doc_name=task.doc_name,
                    text="",
                    lines=[],
                    success=False,
                    error="No text detected"
                )

            lines = []
            for idx, (text, score) in enumerate(zip(texts, scores)):
                if idx < len(rec_boxes):
                    box = rec_boxes[idx]
                    bbox = [int(box[0]), int(box[1]), int(box[2]), int(box[3])]
                elif idx < len(polys):
                    coords = polys[idx]
                    x1 = min(p[0] for p in coords)
                    y1 = min(p[1] for p in coords)
                    x2 = max(p[0] for p in coords)
                    y2 = max(p[1] for p in coords)
                    bbox = [int(x1), int(y1), int(x2), int(y2)]
                else:
                    bbox = [0, 0, 0, 0]

                lines.append({
                    'index': idx,
                    'text': text,
                    'bbox': bbox,
                    'confidence': float(score)
                })

            full_text = '\n'.join(line['text'] for line in lines)

        else:
            # 旧版API (PaddleOCR 2.x)
            result = _ocr_engine.ocr(task.image_path, cls=False)

            if result is None or len(result) == 0:
                return OCRResult(
                    image_path=task.image_path,
                    page_num=task.page_num,
                    doc_name=task.doc_name,
                    text="",
                    lines=[],
                    success=False,
                    error="No text detected"
                )

            page_lines = result[0]
            if not page_lines:
                return OCRResult(
                    image_path=task.image_path,
                    page_num=task.page_num,
                    doc_name=task.doc_name,
                    text="",
                    lines=[],
                    success=False,
                    error="No text detected"
                )

            lines = []
            for idx, line in enumerate(page_lines):
                if line and len(line) >= 2:
                    coords = line[0]
                    text_info = line[1]

                    text = text_info[0] if text_info else ""
                    score = float(text_info[1]) if len(text_info) > 1 else 0.0

                    if coords and len(coords) >= 4:
                        x1 = min(p[0] for p in coords)
                        y1 = min(p[1] for p in coords)
                        x2 = max(p[0] for p in coords)
                        y2 = max(p[1] for p in coords)
                        bbox = [int(x1), int(y1), int(x2), int(y2)]
                    else:
                        bbox = [0, 0, 0, 0]

                    lines.append({
                        'index': idx,
                        'text': text,
                        'bbox': bbox,
                        'confidence': score
                    })

            full_text = '\n'.join(line['text'] for line in lines)

        # 保存结果到文件
        _save_result(task, full_text, lines)

        return OCRResult(
            image_path=task.image_path,
            page_num=task.page_num,
            doc_name=task.doc_name,
            text=full_text,
            lines=lines,
            success=True
        )

    except Exception as e:
        return OCRResult(
            image_path=task.image_path,
            page_num=task.page_num,
            doc_name=task.doc_name,
            text="",
            lines=[],
            success=False,
            error=str(e)
        )


def _save_result(task: OCRTask, text: str, lines: list):
    """保存OCR结果到文件"""
    os.makedirs(task.output_dir, exist_ok=True)

    txt_path = os.path.join(task.output_dir, f"page_{task.page_num:04d}.txt")
    json_path = os.path.join(task.output_dir, f"page_{task.page_num:04d}.json")

    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(text)

    result_dict = {
        "page": task.page_num,
        "success": True,
        "text_length": len(text),
        "source": "paddle_ocr",
        "error": "",
        "lines": lines,
    }

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(result_dict, f, ensure_ascii=False, indent=2)


class ParallelOCRProcessor:
    """并行OCR处理器"""

    def __init__(self, num_workers: int = None):
        """
        初始化并行处理器

        Args:
            num_workers: 工作进程数，默认为 min(CPU核心数, 4)
        """
        if num_workers is None:
            num_workers = min(os.cpu_count() or 2, 4)
        self.num_workers = max(1, num_workers)

    def process_pages(
        self,
        tasks: List[OCRTask],
        progress_callback: Callable[[OCRResult], None] = None,
        skip_existing: bool = True
    ) -> List[OCRResult]:
        """
        并行处理多个页面

        Args:
            tasks: OCR任务列表
            progress_callback: 每完成一页时的回调函数
            skip_existing: 是否跳过已有缓存的页面

        Returns:
            OCR结果列表
        """
        if not tasks:
            return []

        # 过滤已缓存的任务（检查缓存版本和质量）
        tasks_to_process = []
        cached_results = []

        for task in tasks:
            if skip_existing:
                txt_path = os.path.join(task.output_dir, f"page_{task.page_num:04d}.txt")
                json_path = os.path.join(task.output_dir, f"page_{task.page_num:04d}.json")

                if os.path.exists(txt_path) and os.path.exists(json_path):
                    # 读取缓存结果
                    try:
                        with open(json_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)

                        # 验证缓存有效性（版本和质量）
                        if not _is_cache_valid(data):
                            logger.info(f"第{task.page_num}页缓存失效，重新处理")
                            tasks_to_process.append(task)
                            continue

                        with open(txt_path, 'r', encoding='utf-8') as f:
                            text = f.read()

                        cached_result = OCRResult(
                            image_path=task.image_path,
                            page_num=task.page_num,
                            doc_name=task.doc_name,
                            text=text,
                            lines=data.get('lines', []),
                            success=data.get('success', True)
                        )
                        cached_results.append(cached_result)

                        if progress_callback:
                            progress_callback(cached_result)

                        continue
                    except Exception as e:
                        logger.debug(f"第{task.page_num}页缓存读取失败: {e}")

            tasks_to_process.append(task)

        if not tasks_to_process:
            return cached_results

        results = list(cached_results)

        # 单进程模式（用于调试或只有1个worker）
        if self.num_workers == 1:
            _init_worker()
            for task in tasks_to_process:
                result = _process_single_page(task)
                results.append(result)
                if progress_callback:
                    progress_callback(result)
            return results

        # 多进程模式
        # 使用 'spawn' 方法创建进程，避免fork问题
        ctx = mp.get_context('spawn')
        with ctx.Pool(self.num_workers, initializer=_init_worker) as pool:
            for result in pool.imap_unordered(_process_single_page, tasks_to_process):
                results.append(result)
                if progress_callback:
                    progress_callback(result)

        return results

    def get_recommended_workers(self) -> int:
        """获取推荐的工作进程数"""
        cpu_count = os.cpu_count() or 2
        # 推荐使用核心数的一半，最多4个（考虑内存限制）
        return min(max(cpu_count // 2, 1), 4)
