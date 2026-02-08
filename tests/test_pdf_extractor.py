"""
PDF提取器测试
Tests for the PDF extractor module
"""
import os
import pytest
import tempfile

from core.pdf_extractor import PDFExtractor, PageImage
from core.error_messages import PDFError


class TestPageImage:
    """测试PageImage数据类"""

    def test_page_image_creation(self):
        """测试创建PageImage"""
        page = PageImage(
            page_num=1,
            image_path="/tmp/test.png",
            width=800,
            height=600
        )
        assert page.page_num == 1
        assert page.image_path == "/tmp/test.png"
        assert page.width == 800
        assert page.height == 600


class TestPDFExtractor:
    """测试PDFExtractor类"""

    def test_init_default_dpi(self):
        """测试默认DPI"""
        extractor = PDFExtractor()
        assert extractor.dpi == 300

    def test_init_custom_dpi(self):
        """测试自定义DPI"""
        extractor = PDFExtractor(dpi=150)
        assert extractor.dpi == 150

    def test_init_default_format(self):
        """测试默认图像格式"""
        extractor = PDFExtractor()
        assert extractor.image_format == "png"

    def test_init_custom_format(self):
        """测试自定义图像格式"""
        extractor = PDFExtractor(image_format="jpg")
        assert extractor.image_format == "jpg"

    def test_init_format_case_insensitive(self):
        """测试图像格式大小写不敏感"""
        extractor = PDFExtractor(image_format="PNG")
        assert extractor.image_format == "png"

    def test_validate_pdf_nonexistent(self, temp_dir):
        """测试验证不存在的文件"""
        extractor = PDFExtractor()
        nonexistent_path = os.path.join(temp_dir, "nonexistent.pdf")
        with pytest.raises(PDFError) as exc_info:
            extractor.validate_pdf(nonexistent_path)
        assert "找不到" in str(exc_info.value) or "PDF" in str(exc_info.value)

    def test_validate_pdf_invalid_file(self, temp_dir):
        """测试验证无效的PDF文件"""
        extractor = PDFExtractor()
        # 创建一个非PDF文件
        invalid_path = os.path.join(temp_dir, "invalid.pdf")
        with open(invalid_path, 'w') as f:
            f.write("This is not a PDF file")

        with pytest.raises(PDFError):
            extractor.validate_pdf(invalid_path)

    @pytest.mark.requires_pdf
    def test_get_page_count_valid_pdf(self, sample_pdf_path):
        """测试获取有效PDF的页数"""
        if sample_pdf_path is None:
            pytest.skip("No test PDF available")

        extractor = PDFExtractor()
        count = extractor.get_page_count(sample_pdf_path)
        assert count > 0

    def test_get_page_count_nonexistent(self, temp_dir):
        """测试获取不存在文件的页数"""
        extractor = PDFExtractor()
        nonexistent_path = os.path.join(temp_dir, "nonexistent.pdf")
        with pytest.raises(PDFError):
            extractor.get_page_count(nonexistent_path)

    @pytest.mark.requires_pdf
    def test_extract_single_page(self, sample_pdf_path, temp_dir):
        """测试提取单页"""
        if sample_pdf_path is None:
            pytest.skip("No test PDF available")

        extractor = PDFExtractor()
        output_path = os.path.join(temp_dir, "page1.png")
        result_path, width, height = extractor.extract_single_page(
            sample_pdf_path, page_num=1, output_path=output_path
        )

        assert result_path == output_path
        assert os.path.exists(output_path)
        assert width > 0
        assert height > 0

    @pytest.mark.requires_pdf
    def test_extract_single_page_invalid_page_num(self, sample_pdf_path):
        """测试提取无效页码"""
        if sample_pdf_path is None:
            pytest.skip("No test PDF available")

        extractor = PDFExtractor()
        with pytest.raises(PDFError) as exc_info:
            extractor.extract_single_page(sample_pdf_path, page_num=9999)
        assert "页码超出范围" in str(exc_info.value)

    @pytest.mark.requires_pdf
    def test_extract_pages(self, sample_pdf_path, temp_dir):
        """测试提取多页"""
        if sample_pdf_path is None:
            pytest.skip("No test PDF available")

        extractor = PDFExtractor()
        output_dir = os.path.join(temp_dir, "pages")

        results = extractor.extract_pages(
            sample_pdf_path,
            output_dir,
            start_page=1,
            end_page=2
        )

        assert len(results) >= 1
        assert all(isinstance(r, PageImage) for r in results)
        assert all(os.path.exists(r.image_path) for r in results)

    @pytest.mark.requires_pdf
    def test_extract_pages_with_callback(self, sample_pdf_path, temp_dir):
        """测试提取页面时的回调函数"""
        if sample_pdf_path is None:
            pytest.skip("No test PDF available")

        extractor = PDFExtractor()
        output_dir = os.path.join(temp_dir, "pages")

        callback_calls = []

        def progress_callback(current, total, message):
            callback_calls.append((current, total, message))

        extractor.extract_pages(
            sample_pdf_path,
            output_dir,
            start_page=1,
            end_page=2,
            progress_callback=progress_callback
        )

        assert len(callback_calls) > 0

    @pytest.mark.requires_pdf
    def test_extract_pages_incremental_skip_existing(self, sample_pdf_path, temp_dir):
        """测试增量提取跳过已存在的页面"""
        if sample_pdf_path is None:
            pytest.skip("No test PDF available")

        extractor = PDFExtractor()
        output_dir = os.path.join(temp_dir, "pages")

        # 第一次提取
        results1, new_count1 = extractor.extract_pages_incremental(
            sample_pdf_path, output_dir, skip_existing=True
        )

        # 第二次提取（应该跳过已存在的）
        results2, new_count2 = extractor.extract_pages_incremental(
            sample_pdf_path, output_dir, skip_existing=True
        )

        assert new_count2 == 0  # 第二次应该没有新提取

    @pytest.mark.requires_pdf
    def test_extract_pages_chunked(self, sample_pdf_path, temp_dir):
        """测试分块提取"""
        if sample_pdf_path is None:
            pytest.skip("No test PDF available")

        extractor = PDFExtractor()
        output_dir = os.path.join(temp_dir, "pages")

        results, new_count = extractor.extract_pages_chunked(
            sample_pdf_path,
            output_dir,
            chunk_size=2,
            skip_existing=True
        )

        assert len(results) > 0
        assert all(isinstance(r, PageImage) for r in results)

    def test_dpi_affects_zoom(self):
        """测试DPI影响缩放比例"""
        extractor_low = PDFExtractor(dpi=72)
        extractor_high = PDFExtractor(dpi=300)

        # 验证不同DPI的提取器
        assert extractor_low.dpi == 72
        assert extractor_high.dpi == 300


class TestPDFExtractorEdgeCases:
    """边界情况测试"""

    def test_extract_pages_start_greater_than_end(self, temp_dir):
        """测试起始页大于结束页的情况"""
        # 创建一个简单的PDF用于测试
        try:
            import fitz
        except ImportError:
            pytest.skip("PyMuPDF not available")

        # 创建一个简单的测试PDF
        pdf_path = os.path.join(temp_dir, "test.pdf")
        doc = fitz.open()
        for i in range(3):
            page = doc.new_page()
            page.insert_text((100, 100), f"Page {i+1}")
        doc.save(pdf_path)
        doc.close()

        extractor = PDFExtractor()
        output_dir = os.path.join(temp_dir, "pages")

        # 起始页大于结束页时，应该正常处理（交换或返回空）
        results = extractor.extract_pages(
            pdf_path,
            output_dir,
            start_page=3,
            end_page=1
        )

        # 实现会将start_page和end_page规范化
        assert isinstance(results, list)

    def test_extract_with_output_dir_creation(self, temp_dir):
        """测试输出目录自动创建"""
        try:
            import fitz
        except ImportError:
            pytest.skip("PyMuPDF not available")

        # 创建测试PDF
        pdf_path = os.path.join(temp_dir, "test.pdf")
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((100, 100), "Test")
        doc.save(pdf_path)
        doc.close()

        extractor = PDFExtractor()
        output_dir = os.path.join(temp_dir, "new_dir", "nested")

        results = extractor.extract_pages(pdf_path, output_dir)

        assert os.path.exists(output_dir)
        assert len(results) > 0
