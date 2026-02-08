"""
OCR引擎模块
支持多种OCR引擎：
- PaddleOCR: 离线运行，速度快
- Gemini: 在线API，古籍识别效果更好
增加行坐标(bbox)保存功能
"""
import os
import json
import base64
import io
import tempfile
import shutil
import hashlib
from typing import List, Dict, Tuple, Callable, Optional, Any
from dataclasses import dataclass, asdict

from .logging_config import get_logger
from .image_preprocessor import ImagePreprocessor, CV2_AVAILABLE

logger = get_logger("ocr_engine")


# ============================================================================
# OCR 缓存版本控制
# ============================================================================
# 当 OCR 处理逻辑有重大变化时（如添加图片缩放），递增此版本号
# 这会使所有旧缓存失效并重新处理
OCR_CACHE_VERSION = 2  # v2: 添加了大图片自动缩放逻辑

# OCR 结果质量阈值
# 如果缓存的 OCR 结果质量低于此阈值，将重新处理
MIN_OCR_CONFIDENCE = 0.3  # 最低平均置信度
MIN_OCR_TEXT_LENGTH = 10  # 最少字符数（排除空白结果）


def _compute_config_hash(engine: str, preprocess: bool) -> str:
    """计算 OCR 配置的哈希值，用于检测配置变化"""
    config_str = f"engine={engine},preprocess={preprocess},version={OCR_CACHE_VERSION}"
    return hashlib.md5(config_str.encode()).hexdigest()[:8]


# 默认Gemini API Key（用户需要在设置中填入自己的API密钥）
DEFAULT_GEMINI_API_KEY = ""

# Gemini OCR提示词
GEMINI_OCR_PROMPT = """請識別這張古籍圖片中的所有文字。
要求：
1. 這是豎排古籍，請從右到左、從上到下識別
2. 保持原文換行格式
3. 保留繁體字原貌，不要轉換為簡體
4. 無法識別的字用 □ 表示
5. 忽略印章、批註等非正文內容
6. 只輸出識別的文字，不要添加解釋
"""


@dataclass
class OCRLine:
    """OCR识别行"""
    index: int
    text: str
    bbox: List[int]  # [x1, y1, x2, y2]
    confidence: float


@dataclass
class OCRResult:
    """OCR识别结果"""
    page: int
    success: bool
    text: str
    text_length: int
    lines: List[OCRLine]
    source: str = "paddle_ocr"
    error: str = ""
    cache_version: int = 0  # 缓存版本号
    config_hash: str = ""   # 配置哈希值

    def to_dict(self, config_hash: str = "") -> Dict[str, Any]:
        """转换为字典（用于JSON保存）"""
        return {
            "page": self.page,
            "success": self.success,
            "text_length": self.text_length,
            "source": self.source,
            "error": self.error,
            "lines": [asdict(line) for line in self.lines],
            # 缓存元数据
            "cache_version": OCR_CACHE_VERSION,
            "config_hash": config_hash or self.config_hash,
        }

    def get_average_confidence(self) -> float:
        """计算平均置信度"""
        if not self.lines:
            return 0.0
        valid_lines = [l for l in self.lines if l.confidence > 0]
        if not valid_lines:
            return 0.0
        return sum(l.confidence for l in valid_lines) / len(valid_lines)

    def is_valid_cache(self, expected_config_hash: str = "") -> bool:
        """
        检查缓存是否有效

        Returns:
            True 如果缓存有效，False 如果需要重新处理
        """
        # 1. 检查版本号
        if self.cache_version != OCR_CACHE_VERSION:
            logger.debug(f"缓存版本不匹配: {self.cache_version} != {OCR_CACHE_VERSION}")
            return False

        # 2. 检查配置哈希（如果提供）
        if expected_config_hash and self.config_hash != expected_config_hash:
            logger.debug(f"配置哈希不匹配: {self.config_hash} != {expected_config_hash}")
            return False

        # 3. 检查结果质量（避免使用失败的缓存）
        if self.success:
            avg_conf = self.get_average_confidence()
            if avg_conf < MIN_OCR_CONFIDENCE and self.text_length > 0:
                logger.debug(f"OCR 质量过低: 平均置信度 {avg_conf:.2f} < {MIN_OCR_CONFIDENCE}")
                return False

        return True

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "OCRResult":
        """从字典创建"""
        lines = [OCRLine(**line) for line in d.get("lines", [])]
        text = "\n".join(line.text for line in lines)
        return cls(
            page=d.get("page", 0),
            success=d.get("success", False),
            text=text,
            text_length=d.get("text_length", 0),
            lines=lines,
            source=d.get("source", "paddle_ocr"),
            error=d.get("error", ""),
            # 缓存元数据（旧缓存没有这些字段，默认为 0 和空字符串）
            cache_version=d.get("cache_version", 0),
            config_hash=d.get("config_hash", ""),
        )


class OCREngine:
    """OCR引擎 - 支持PaddleOCR和Gemini"""

    # Type hints for class attributes
    engine: str
    use_gpu: bool
    use_fast_model: bool
    gemini_api_key: str
    _ocr: Optional[Any]  # PaddleOCR instance
    _gemini_client: Optional[Any]  # Gemini client
    _initialized: bool
    preprocess: bool
    _preprocessor: Optional[Any]  # ImagePreprocessor instance

    def __init__(
        self,
        engine: str = "gemini",  # "paddle" 或 "gemini"
        use_gpu: bool = False,
        use_fast_model: bool = True,
        gemini_api_key: Optional[str] = None,
        preprocess: bool = False,
        preprocess_denoise: bool = True,
        preprocess_binarize: bool = True,
        preprocess_deskew: bool = False,
    ) -> None:
        """
        初始化OCR引擎

        Args:
            engine: OCR引擎类型 ("paddle" 或 "gemini")
            use_gpu: 是否使用GPU加速 (仅PaddleOCR)
            use_fast_model: 是否使用快速模型 (仅PaddleOCR)
            gemini_api_key: Gemini API密钥 (仅Gemini)
            preprocess: 是否启用图像预处理
            preprocess_denoise: 是否去噪
            preprocess_binarize: 是否二值化
            preprocess_deskew: 是否倾斜校正
        """
        self.engine = engine
        self.use_gpu = use_gpu
        self.use_fast_model = use_fast_model
        self.gemini_api_key = gemini_api_key or DEFAULT_GEMINI_API_KEY
        self._ocr = None
        self._gemini_client = None
        self._initialized = False

        # 图像预处理设置
        self.preprocess = preprocess
        self._preprocessor = None
        if preprocess and CV2_AVAILABLE:
            self._preprocessor = ImagePreprocessor(
                denoise=preprocess_denoise,
                binarize=preprocess_binarize,
                deskew=preprocess_deskew,
                contrast_enhance=True,
            )
            logger.info("图像预处理已启用")
        elif preprocess and not CV2_AVAILABLE:
            logger.warning("OpenCV未安装，图像预处理功能不可用")

        # 计算配置哈希（用于缓存验证）
        self._config_hash = _compute_config_hash(self.engine, self.preprocess)

    def get_config_hash(self) -> str:
        """获取当前配置的哈希值"""
        return self._config_hash

    def _ensure_initialized(self) -> None:
        """确保OCR引擎已初始化"""
        if self._initialized:
            return

        if self.engine == "gemini":
            self._init_gemini()
        else:
            self._init_paddle()

        self._initialized = True

    def _init_paddle(self) -> None:
        """初始化PaddleOCR"""
        from paddleocr import PaddleOCR
        import paddleocr

        logger.info("正在初始化PaddleOCR (首次运行会下载模型)...")

        # 检查版本，2.x 和 3.x 的参数不同
        version = paddleocr.__version__
        is_v3 = version.startswith('3.')

        # 启用 use_textline_orientation 以支持竖排古籍文字
        if is_v3:
            # PaddleOCR 3.x - 不支持 show_log 参数
            self._ocr = PaddleOCR(
                lang='ch',
                ocr_version='PP-OCRv4',
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=True,
            )
        else:
            # PaddleOCR 2.x - 支持 show_log 参数
            self._ocr = PaddleOCR(
                lang='ch',
                ocr_version='PP-OCRv4',
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=True,
                show_log=False,
            )

        logger.info(f"PaddleOCR {version} 初始化完成")

    def _init_gemini(self) -> None:
        """初始化Gemini"""
        try:
            from google import genai
        except ImportError:
            raise ImportError(
                "Gemini OCR 需要 google-genai 庫。\n"
                "請在終端運行: pip install google-genai\n"
                "或者在設置中選擇 PaddleOCR 引擎。"
            )

        logger.info("正在初始化Gemini...")
        self._gemini_client = genai.Client(api_key=self.gemini_api_key)
        logger.info("Gemini初始化完成")

    def ocr_image(self, image_path: str, page_num: int = 0) -> OCRResult:
        """
        对单张图片进行OCR

        Args:
            image_path: 图片路径
            page_num: 页码（用于记录）

        Returns:
            OCR结果
        """
        self._ensure_initialized()

        # 应用图像预处理
        processed_path = image_path
        temp_file = None

        if self._preprocessor is not None:
            try:
                # 创建临时文件用于存储预处理后的图像
                suffix = os.path.splitext(image_path)[1] or '.png'
                temp_file = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
                temp_file.close()
                processed_path = self._preprocessor.process(image_path, temp_file.name)
                logger.debug(f"图像预处理完成: {image_path} -> {processed_path}")
            except Exception as e:
                logger.warning(f"图像预处理失败，使用原图: {e}")
                processed_path = image_path
                if temp_file:
                    try:
                        os.unlink(temp_file.name)
                    except Exception:
                        pass
                    temp_file = None

        try:
            if self.engine == "gemini":
                return self._ocr_with_gemini(processed_path, page_num)
            else:
                return self._ocr_with_paddle(processed_path, page_num)
        finally:
            # 清理临时文件
            if temp_file:
                try:
                    os.unlink(temp_file.name)
                except Exception:
                    pass

    def _ocr_with_gemini(self, image_path: str, page_num: int) -> OCRResult:
        """使用Gemini进行OCR"""
        try:
            from PIL import Image

            # 读取并压缩图片
            img = Image.open(image_path)
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')

            # 压缩图片到2MB以内
            buffer = io.BytesIO()
            quality = 85
            while quality > 20:
                buffer.seek(0)
                buffer.truncate()
                img.save(buffer, format='JPEG', quality=quality, optimize=True)
                if len(buffer.getvalue()) <= 2 * 1024 * 1024:
                    break
                quality -= 15

            # 编码为base64
            image_data = base64.b64encode(buffer.getvalue()).decode('utf-8')

            # 调用Gemini API
            response = self._gemini_client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[
                    {
                        "parts": [
                            {"text": GEMINI_OCR_PROMPT},
                            {
                                "inline_data": {
                                    "mime_type": "image/jpeg",
                                    "data": image_data
                                }
                            }
                        ]
                    }
                ]
            )

            # 提取文本
            text = response.text.strip() if response.text else ""

            # 按行分割
            text_lines = text.split('\n')
            lines = []
            for idx, line_text in enumerate(text_lines):
                if line_text.strip():
                    lines.append(OCRLine(
                        index=idx,
                        text=line_text,
                        bbox=[0, 0, 0, 0],  # Gemini不返回坐标
                        confidence=0.95,  # Gemini通常准确度较高
                    ))

            return OCRResult(
                page=page_num,
                success=True,
                text=text,
                text_length=len(text),
                lines=lines,
                source="gemini",
            )

        except Exception as e:
            return OCRResult(
                page=page_num,
                success=False,
                text="",
                text_length=0,
                lines=[],
                source="gemini",
                error=str(e),
            )

    def _ocr_with_paddle(self, image_path: str, page_num: int) -> OCRResult:
        """使用PaddleOCR进行OCR"""
        try:
            # 尝试新版API (PaddleOCR 3.x)
            if hasattr(self._ocr, 'predict'):
                return self._ocr_with_paddle_new(image_path, page_num)
            else:
                # 旧版API (PaddleOCR 2.x)
                return self._ocr_with_paddle_old(image_path, page_num)

        except Exception as e:
            return OCRResult(
                page=page_num,
                success=False,
                text="",
                text_length=0,
                lines=[],
                error=str(e),
            )

    def _ocr_with_paddle_new(self, image_path: str, page_num: int) -> OCRResult:
        """使用PaddleOCR 3.x (predict API)"""
        # PaddleOCR 3.x 有 4000 像素的硬编码限制，超过会自动缩放导致 OCR 检测失败
        # 经测试，将大图缩放到约 2700 像素时 OCR 效果最佳
        MAX_SIDE = 2800

        from PIL import Image

        actual_path = image_path
        temp_resized = None

        try:
            img = Image.open(image_path)
            width, height = img.size
            max_dim = max(width, height)

            if max_dim > MAX_SIDE:
                # 需要缩放
                scale = MAX_SIDE / max_dim
                new_width = int(width * scale)
                new_height = int(height * scale)

                logger.info(f"图片尺寸 {width}x{height} 超过 {MAX_SIDE}，缩放到 {new_width}x{new_height}")

                # 使用高质量缩放
                img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

                # 保存到临时文件
                temp_resized = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
                temp_resized.close()
                img_resized.save(temp_resized.name, 'PNG')
                actual_path = temp_resized.name

            img.close()
        except Exception as e:
            logger.warning(f"图片尺寸检查失败，使用原图: {e}")

        try:
            result = self._ocr.predict(actual_path)
        finally:
            # 清理临时文件
            if temp_resized:
                try:
                    os.unlink(temp_resized.name)
                except Exception:
                    pass

        if result is None or len(result) == 0:
            return OCRResult(
                page=page_num,
                success=False,
                text="",
                text_length=0,
                lines=[],
                error="No text detected",
            )

        page_result = result[0]
        if not isinstance(page_result, dict):
            return OCRResult(
                page=page_num,
                success=False,
                text="",
                text_length=0,
                lines=[],
                error=f"Unexpected result format: {type(page_result)}",
            )

        texts = page_result.get('rec_texts', [])
        scores = page_result.get('rec_scores', [])
        polys = page_result.get('dt_polys', [])
        rec_boxes = page_result.get('rec_boxes', [])

        if not texts:
            return OCRResult(
                page=page_num,
                success=False,
                text="",
                text_length=0,
                lines=[],
                error="No text detected",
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

            lines.append(OCRLine(
                index=idx,
                text=text,
                bbox=bbox,
                confidence=float(score),
            ))

        full_text = '\n'.join(line.text for line in lines)

        return OCRResult(
            page=page_num,
            success=True,
            text=full_text,
            text_length=len(full_text),
            lines=lines,
        )

    def _ocr_with_paddle_old(self, image_path: str, page_num: int) -> OCRResult:
        """使用PaddleOCR 2.x (ocr API)"""
        result = self._ocr.ocr(image_path, cls=False)

        if result is None or len(result) == 0:
            return OCRResult(
                page=page_num,
                success=False,
                text="",
                text_length=0,
                lines=[],
                error="No text detected",
            )

        page_lines = result[0]
        if not page_lines:
            return OCRResult(
                page=page_num,
                success=False,
                text="",
                text_length=0,
                lines=[],
                error="No text detected",
            )

        lines = []
        for idx, line in enumerate(page_lines):
            if line and len(line) >= 2:
                coords = line[0]  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                text_info = line[1]  # (text, confidence)

                text = text_info[0] if text_info else ""
                score = float(text_info[1]) if len(text_info) > 1 else 0.0

                # 从四点坐标提取bbox
                if coords and len(coords) >= 4:
                    x1 = min(p[0] for p in coords)
                    y1 = min(p[1] for p in coords)
                    x2 = max(p[0] for p in coords)
                    y2 = max(p[1] for p in coords)
                    bbox = [int(x1), int(y1), int(x2), int(y2)]
                else:
                    bbox = [0, 0, 0, 0]

                lines.append(OCRLine(
                    index=idx,
                    text=text,
                    bbox=bbox,
                    confidence=score,
                ))

        full_text = '\n'.join(line.text for line in lines)

        return OCRResult(
            page=page_num,
            success=True,
            text=full_text,
            text_length=len(full_text),
            lines=lines,
        )

    def process_images(
        self,
        image_paths: List[Tuple[int, str]],  # [(page_num, path), ...]
        output_dir: str,
        skip_existing: bool = True,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Tuple[List[OCRResult], int]:
        """
        批量处理图片

        Args:
            image_paths: 图片路径列表 [(页码, 路径), ...]
            output_dir: 输出目录
            skip_existing: 是否跳过已存在的结果（会自动检查缓存版本和质量）
            progress_callback: 进度回调

        Returns:
            (OCR结果列表, 新处理数量)
        """
        os.makedirs(output_dir, exist_ok=True)

        results = []
        new_count = 0
        total = len(image_paths)
        config_hash = self.get_config_hash()

        for idx, (page_num, image_path) in enumerate(image_paths):
            txt_path = os.path.join(output_dir, f"page_{page_num:04d}.txt")
            json_path = os.path.join(output_dir, f"page_{page_num:04d}.json")

            # 检查缓存（包括版本和质量验证）
            cache_valid = False
            if skip_existing and os.path.exists(txt_path) and os.path.exists(json_path):
                try:
                    with open(json_path, 'r', encoding='utf-8') as f:
                        result = OCRResult.from_dict(json.load(f))
                    with open(txt_path, 'r', encoding='utf-8') as f:
                        result.text = f.read()

                    # 验证缓存有效性
                    if result.is_valid_cache(config_hash):
                        results.append(result)
                        cache_valid = True
                        if progress_callback:
                            progress_callback(idx + 1, total, f"第{page_num}页 (已缓存)")
                    else:
                        logger.info(f"第{page_num}页缓存失效，重新处理")
                except Exception as e:
                    logger.debug(f"第{page_num}页缓存读取失败: {e}")

            if cache_valid:
                continue

            # OCR处理
            result = self.ocr_image(image_path, page_num)
            results.append(result)

            # 保存结果（包含版本和配置信息）
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(result.text)

            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(result.to_dict(config_hash), f, ensure_ascii=False, indent=2)

            new_count += 1

            if progress_callback:
                status = "完成" if result.success else f"失败: {result.error}"
                progress_callback(idx + 1, total, f"第{page_num}页 {status}")

        return results, new_count

    def get_cached_result(
        self,
        output_dir: str,
        page_num: int,
        validate: bool = True
    ) -> Optional[OCRResult]:
        """
        获取缓存的OCR结果

        Args:
            output_dir: 输出目录
            page_num: 页码
            validate: 是否验证缓存有效性（版本和质量）

        Returns:
            OCR结果，如果不存在或无效返回None
        """
        txt_path = os.path.join(output_dir, f"page_{page_num:04d}.txt")
        json_path = os.path.join(output_dir, f"page_{page_num:04d}.json")

        if not os.path.exists(txt_path) or not os.path.exists(json_path):
            return None

        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                result = OCRResult.from_dict(json.load(f))
            with open(txt_path, 'r', encoding='utf-8') as f:
                result.text = f.read()

            # 验证缓存有效性
            if validate and not result.is_valid_cache(self.get_config_hash()):
                logger.debug(f"第{page_num}页缓存无效")
                return None

            return result
        except Exception:
            return None

    def count_cached_pages(self, output_dir: str) -> int:
        """
        统计已缓存的页数

        Args:
            output_dir: 输出目录

        Returns:
            已缓存页数
        """
        if not os.path.exists(output_dir):
            return 0

        count = 0
        for f in os.listdir(output_dir):
            if f.endswith('.txt') and f.startswith('page_'):
                count += 1

        return count
