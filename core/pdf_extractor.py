"""
PDF提取模块
将PDF页面转换为图片，供OCR使用
"""
import os
from typing import List, Tuple, Callable, Optional
from dataclasses import dataclass

from .error_messages import translate_error, PDFError
from .memory_utils import MemoryManager, force_gc, log_memory_status
from .logging_config import get_logger

logger = get_logger("pdf_extractor")


@dataclass
class PageImage:
    """页面图片信息"""
    page_num: int
    image_path: str
    width: int
    height: int


class PDFExtractor:
    """PDF提取器"""

    # Type hints for class attributes
    dpi: int
    image_format: str

    def __init__(self, dpi: int = 300, image_format: str = "png") -> None:
        """
        初始化PDF提取器

        Args:
            dpi: 图像分辨率
            image_format: 图像格式 (png/jpg)
        """
        self.dpi = dpi
        self.image_format = image_format.lower()

    def validate_pdf(self, pdf_path: str) -> None:
        """
        验证PDF文件

        Args:
            pdf_path: PDF文件路径

        Raises:
            PDFError: 文件不存在或不是有效的PDF
        """
        import fitz  # PyMuPDF

        if not os.path.exists(pdf_path):
            raise PDFError(f"找不到指定的PDF文件: {os.path.basename(pdf_path)}")

        try:
            doc = fitz.open(pdf_path)
            if not doc.is_pdf:
                doc.close()
                raise PDFError(f"不是有效的PDF文件: {os.path.basename(pdf_path)}")
            doc.close()
        except PDFError:
            raise
        except Exception as e:
            error_msg = translate_error(e)
            raise PDFError(f"无法打开PDF文件: {error_msg}", original_error=e)

    def get_page_count(self, pdf_path: str) -> int:
        """
        获取PDF页数

        Args:
            pdf_path: PDF文件路径

        Returns:
            页数

        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 文件不是有效的PDF
        """
        import fitz  # PyMuPDF

        self.validate_pdf(pdf_path)

        doc = fitz.open(pdf_path)
        count = len(doc)
        doc.close()

        return count

    def extract_pages(
        self,
        pdf_path: str,
        output_dir: str,
        start_page: int = 1,
        end_page: Optional[int] = None,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> List[PageImage]:
        """
        提取PDF页面为图片

        Args:
            pdf_path: PDF文件路径
            output_dir: 输出目录
            start_page: 起始页码（从1开始）
            end_page: 结束页码（None表示到最后）
            progress_callback: 进度回调函数 (current, total, message)

        Returns:
            页面图片信息列表
        """
        import fitz  # PyMuPDF

        os.makedirs(output_dir, exist_ok=True)

        doc = fitz.open(pdf_path)
        total_pages = len(doc)

        if end_page is None:
            end_page = total_pages

        # 确保页码范围有效
        start_page = max(1, min(start_page, total_pages))
        end_page = max(start_page, min(end_page, total_pages))

        results = []
        zoom = self.dpi / 72  # 72是PDF默认DPI
        matrix = fitz.Matrix(zoom, zoom)

        for page_num in range(start_page, end_page + 1):
            # 检查是否已存在
            image_name = f"page_{page_num:04d}.{self.image_format}"
            image_path = os.path.join(output_dir, image_name)

            if os.path.exists(image_path):
                # 读取已存在的图片尺寸
                from PIL import Image
                with Image.open(image_path) as img:
                    width, height = img.size

                results.append(PageImage(
                    page_num=page_num,
                    image_path=image_path,
                    width=width,
                    height=height,
                ))

                if progress_callback:
                    progress_callback(
                        page_num - start_page + 1,
                        end_page - start_page + 1,
                        f"第{page_num}页 (已缓存)"
                    )
                continue

            # 提取页面
            page = doc.load_page(page_num - 1)  # fitz使用0索引
            pix = page.get_pixmap(matrix=matrix)

            # 保存图片
            if self.image_format == "png":
                pix.save(image_path)
            else:
                # JPG格式
                pix.pil_save(image_path, format="JPEG", quality=95)

            results.append(PageImage(
                page_num=page_num,
                image_path=image_path,
                width=pix.width,
                height=pix.height,
            ))

            if progress_callback:
                progress_callback(
                    page_num - start_page + 1,
                    end_page - start_page + 1,
                    f"第{page_num}页"
                )

        doc.close()

        return results

    def extract_single_page(
        self,
        pdf_path: str,
        page_num: int,
        output_path: Optional[str] = None
    ) -> Tuple[str, int, int]:
        """
        提取单个页面

        Args:
            pdf_path: PDF文件路径
            page_num: 页码（从1开始）
            output_path: 输出路径（可选）

        Returns:
            (图片路径, 宽度, 高度)
        """
        import fitz
        import tempfile

        doc = fitz.open(pdf_path)

        if page_num < 1 or page_num > len(doc):
            doc.close()
            raise PDFError(f"页码超出范围: 请求第{page_num}页，但文件只有{len(doc)}页")

        page = doc.load_page(page_num - 1)

        zoom = self.dpi / 72
        matrix = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=matrix)

        if output_path is None:
            fd, output_path = tempfile.mkstemp(suffix=f".{self.image_format}")
            os.close(fd)

        if self.image_format == "png":
            pix.save(output_path)
        else:
            pix.pil_save(output_path, format="JPEG", quality=95)

        width, height = pix.width, pix.height

        doc.close()

        return output_path, width, height

    def extract_pages_incremental(
        self,
        pdf_path: str,
        output_dir: str,
        skip_existing: bool = True,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Tuple[List[PageImage], int]:
        """
        增量提取页面（跳过已存在的）

        Args:
            pdf_path: PDF文件路径
            output_dir: 输出目录
            skip_existing: 是否跳过已存在的图片
            progress_callback: 进度回调

        Returns:
            (页面图片列表, 新提取数量)
        """
        import fitz

        os.makedirs(output_dir, exist_ok=True)

        doc = fitz.open(pdf_path)
        total_pages = len(doc)

        results = []
        new_count = 0

        zoom = self.dpi / 72
        matrix = fitz.Matrix(zoom, zoom)

        for page_num in range(1, total_pages + 1):
            image_name = f"page_{page_num:04d}.{self.image_format}"
            image_path = os.path.join(output_dir, image_name)

            if skip_existing and os.path.exists(image_path):
                # 读取已存在的图片尺寸
                from PIL import Image
                with Image.open(image_path) as img:
                    width, height = img.size

                results.append(PageImage(
                    page_num=page_num,
                    image_path=image_path,
                    width=width,
                    height=height,
                ))

                if progress_callback:
                    progress_callback(page_num, total_pages, f"第{page_num}页 (已缓存)")
                continue

            # 提取新页面
            page = doc.load_page(page_num - 1)
            pix = page.get_pixmap(matrix=matrix)

            if self.image_format == "png":
                pix.save(image_path)
            else:
                pix.pil_save(image_path, format="JPEG", quality=95)

            results.append(PageImage(
                page_num=page_num,
                image_path=image_path,
                width=pix.width,
                height=pix.height,
            ))

            new_count += 1

            if progress_callback:
                progress_callback(page_num, total_pages, f"第{page_num}页")

        doc.close()

        return results, new_count

    def extract_pages_chunked(
        self,
        pdf_path: str,
        output_dir: str,
        chunk_size: int = 50,
        skip_existing: bool = True,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Tuple[List[PageImage], int]:
        """
        分块提取页面（适用于大PDF，内存优化）

        每处理完一个chunk后释放fitz文档句柄并执行垃圾回收，
        显著降低大PDF处理时的内存占用。

        Args:
            pdf_path: PDF文件路径
            output_dir: 输出目录
            chunk_size: 每块处理的页数（默认50）
            skip_existing: 是否跳过已存在的图片
            progress_callback: 进度回调函数 (current, total, message)

        Returns:
            (页面图片列表, 新提取数量)
        """
        import fitz

        os.makedirs(output_dir, exist_ok=True)

        # 先获取总页数
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        doc.close()

        logger.info(f"开始分块提取PDF: {os.path.basename(pdf_path)}, 总页数: {total_pages}, 分块大小: {chunk_size}")
        log_memory_status("分块提取开始前")

        results = []
        new_count = 0

        zoom = self.dpi / 72
        matrix = fitz.Matrix(zoom, zoom)

        # 分块处理
        for chunk_start in range(1, total_pages + 1, chunk_size):
            chunk_end = min(chunk_start + chunk_size - 1, total_pages)

            logger.debug(f"处理分块: 第{chunk_start}-{chunk_end}页")

            # 每个块单独打开文档
            doc = fitz.open(pdf_path)

            for page_num in range(chunk_start, chunk_end + 1):
                image_name = f"page_{page_num:04d}.{self.image_format}"
                image_path = os.path.join(output_dir, image_name)

                if skip_existing and os.path.exists(image_path):
                    # 读取已存在的图片尺寸
                    from PIL import Image
                    with Image.open(image_path) as img:
                        width, height = img.size

                    results.append(PageImage(
                        page_num=page_num,
                        image_path=image_path,
                        width=width,
                        height=height,
                    ))

                    if progress_callback:
                        progress_callback(page_num, total_pages, f"第{page_num}页 (已缓存)")
                    continue

                # 提取新页面
                page = doc.load_page(page_num - 1)
                pix = page.get_pixmap(matrix=matrix)

                if self.image_format == "png":
                    pix.save(image_path)
                else:
                    pix.pil_save(image_path, format="JPEG", quality=95)

                results.append(PageImage(
                    page_num=page_num,
                    image_path=image_path,
                    width=pix.width,
                    height=pix.height,
                ))

                new_count += 1

                if progress_callback:
                    progress_callback(page_num, total_pages, f"第{page_num}页")

            # 关闭文档并释放内存
            doc.close()
            del doc

            # 每个块处理完后强制垃圾回收
            force_gc()
            log_memory_status(f"分块{chunk_start}-{chunk_end}处理完成")

        logger.info(f"分块提取完成: 新提取{new_count}页")
        log_memory_status("分块提取结束")

        return results, new_count
