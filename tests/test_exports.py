"""
导出模块测试
Tests for the export modules
"""
import os
import sys
import pytest
import tempfile
import shutil

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHTMLReportGenerator:
    """测试HTML报告生成器"""

    @pytest.fixture
    def project_with_data(self, temp_dir):
        """创建带有测试数据的项目"""
        from models.project import ProjectManager
        from models.match_result import MatchResult, MatchResultManager

        # 创建项目
        manager = ProjectManager(root_dir=temp_dir)
        project = manager.create_project("测试项目")

        # 添加一些匹配结果
        match_manager = MatchResultManager(project.db_path)
        for i in range(5):
            match = MatchResult(
                source_doc_id=1,
                source_page=i + 1,
                source_start=0,
                source_end=20,
                source_text=f"子曰學而時習之不亦說乎{i}",
                target_doc_id=2,
                target_page=i * 2 + 1,
                target_text=f"子曰學而時習之不亦樂乎{i}",
                confidence=0.7 + i * 0.05,
                match_type="whoosh",
                scores={"whoosh": 0.8, "simhash": 0.0}
            )
            match_manager.add_match(match)

        return project

    def test_html_report_generation(self, project_with_data):
        """测试HTML报告生成"""
        from export.html_report import HTMLReportGenerator

        generator = HTMLReportGenerator(project_with_data)
        output_path = generator.generate()

        assert os.path.exists(output_path)
        assert output_path.endswith('.html')

        # 检查文件内容
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()

        assert '<!DOCTYPE html>' in content
        assert '古籍引文匹配' in content

    def test_html_report_empty_matches(self, temp_dir):
        """测试空匹配列表的报告"""
        from models.project import ProjectManager
        from export.html_report import HTMLReportGenerator

        # 创建没有匹配的项目
        manager = ProjectManager(root_dir=temp_dir)
        project = manager.create_project("空项目")

        generator = HTMLReportGenerator(project)
        output_path = generator.generate()

        assert os.path.exists(output_path)

    def test_html_report_contains_stats(self, project_with_data):
        """测试报告包含统计信息"""
        from export.html_report import HTMLReportGenerator

        generator = HTMLReportGenerator(project_with_data)
        output_path = generator.generate()

        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 检查统计区域
        assert '數據總覽' in content or '总匹配' in content.replace('總', '总')


class TestExcelReportGenerator:
    """测试Excel报告生成器"""

    @pytest.fixture
    def project_with_data(self, temp_dir):
        """创建带有测试数据的项目"""
        from models.project import ProjectManager
        from models.match_result import MatchResult, MatchResultManager

        manager = ProjectManager(root_dir=temp_dir)
        project = manager.create_project("测试项目")

        match_manager = MatchResultManager(project.db_path)
        for i in range(3):
            match = MatchResult(
                source_doc_id=1,
                source_page=i + 1,
                source_text=f"测试文本{i}",
                target_doc_id=2,
                target_page=i + 1,
                target_text=f"匹配文本{i}",
                confidence=0.8
            )
            match_manager.add_match(match)

        return project

    def test_excel_report_generation(self, project_with_data):
        """测试Excel报告生成"""
        try:
            from export.excel_report import ExcelReportGenerator
        except ImportError:
            pytest.skip("openpyxl not available")

        generator = ExcelReportGenerator(project_with_data)
        output_path = generator.generate()

        assert os.path.exists(output_path)
        assert output_path.endswith('.xlsx')


class TestWordReportGenerator:
    """测试Word报告生成器"""

    @pytest.fixture
    def project_with_data(self, temp_dir):
        """创建带有测试数据的项目"""
        from models.project import ProjectManager
        from models.match_result import MatchResult, MatchResultManager

        manager = ProjectManager(root_dir=temp_dir)
        project = manager.create_project("测试项目")

        match_manager = MatchResultManager(project.db_path)
        match = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="测试文本",
            target_doc_id=2,
            target_page=1,
            target_text="匹配文本",
            confidence=0.9
        )
        match_manager.add_match(match)

        return project

    def test_word_report_generation(self, project_with_data):
        """测试Word报告生成"""
        try:
            from export.word_report import WordReportGenerator
        except ImportError:
            pytest.skip("python-docx not available")

        generator = WordReportGenerator(project_with_data)
        output_path = generator.generate()

        assert os.path.exists(output_path)
        assert output_path.endswith('.docx')


class TestPDFReportGenerator:
    """测试PDF报告生成器"""

    @pytest.fixture
    def project_with_data(self, temp_dir):
        """创建带有测试数据的项目"""
        from models.project import ProjectManager
        from models.match_result import MatchResult, MatchResultManager

        manager = ProjectManager(root_dir=temp_dir)
        project = manager.create_project("测试项目")

        match_manager = MatchResultManager(project.db_path)
        match = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="测试文本",
            target_doc_id=2,
            target_page=1,
            target_text="匹配文本",
            confidence=0.85
        )
        match_manager.add_match(match)

        return project

    def test_pdf_report_generation(self, project_with_data):
        """测试PDF报告生成"""
        try:
            from export.pdf_report import PDFReportGenerator
        except ImportError:
            pytest.skip("reportlab not available")

        generator = PDFReportGenerator(project_with_data)
        try:
            output_path = generator.generate()
            assert os.path.exists(output_path)
            assert output_path.endswith('.pdf')
        except ImportError as e:
            if 'weasyprint' in str(e).lower():
                pytest.skip("weasyprint not available")
            raise


class TestHighlightUtils:
    """测试高亮工具函数"""

    def test_find_matching_spans(self):
        """测试查找匹配片段"""
        from export.highlight_utils import find_matching_spans

        source = "子曰學而時習之不亦說乎"
        target = "子曰學而時習之不亦樂乎"

        source_spans, target_spans = find_matching_spans(source, target)

        assert len(source_spans) > 0
        assert len(target_spans) > 0

    def test_highlight_text(self):
        """测试文本高亮"""
        from export.highlight_utils import highlight_text

        text = "子曰學而時習之"
        spans = [(0, 2), (5, 8)]

        result = highlight_text(text, spans)

        assert isinstance(result, str)
        assert '<mark>' in result

    def test_highlight_text_empty_spans(self):
        """测试空片段的高亮"""
        from export.highlight_utils import highlight_text

        text = "测试文本"
        spans = []

        result = highlight_text(text, spans)

        assert '<mark>' not in result

    def test_calculate_match_length(self):
        """测试计算匹配长度"""
        from export.highlight_utils import calculate_match_length

        source = "子曰學而時習之不亦說乎"
        target = "子曰學而時習之不亦樂乎"

        length = calculate_match_length(source, target)

        assert length > 0
        # 大部分字符应该匹配
        assert length >= 8

    def test_calculate_match_length_no_match(self):
        """测试无匹配时的长度"""
        from export.highlight_utils import calculate_match_length

        source = "完全不同"
        target = "另外一段"

        length = calculate_match_length(source, target)

        assert length == 0

    def test_highlight_text_by_lines(self):
        """测试按行高亮"""
        from export.highlight_utils import highlight_text_by_lines

        text = "第一行内容\n第二行内容"
        spans = [(0, 5)]

        result = highlight_text_by_lines(text, spans)

        assert isinstance(result, str)


class TestExportIntegration:
    """导出模块集成测试"""

    @pytest.fixture
    def full_project(self, temp_dir):
        """创建完整的测试项目"""
        from models.project import ProjectManager
        from models.match_result import MatchResult, MatchResultManager

        manager = ProjectManager(root_dir=temp_dir)
        project = manager.create_project("完整测试项目")

        # 添加多种置信度的匹配
        match_manager = MatchResultManager(project.db_path)

        test_data = [
            (0.95, "whoosh", "高置信度匹配文本"),
            (0.75, "simhash", "中置信度匹配文本"),
            (0.5, "whoosh", "低置信度匹配文本"),
        ]

        for i, (conf, match_type, text) in enumerate(test_data):
            match = MatchResult(
                source_doc_id=1,
                source_page=i + 1,
                source_start=0,
                source_end=len(text),
                source_text=text,
                target_doc_id=2,
                target_page=i * 2 + 1,
                target_text=text + "目标",
                confidence=conf,
                match_type=match_type,
                scores={match_type: conf}
            )
            match_manager.add_match(match)

        return project

    def test_all_export_formats(self, full_project):
        """测试所有导出格式"""
        from export.html_report import HTMLReportGenerator

        # HTML
        html_gen = HTMLReportGenerator(full_project)
        html_path = html_gen.generate()
        assert os.path.exists(html_path)

        # Excel (如果可用)
        try:
            from export.excel_report import ExcelReportGenerator
            excel_gen = ExcelReportGenerator(full_project)
            excel_path = excel_gen.generate()
            assert os.path.exists(excel_path)
        except ImportError:
            pass

        # Word (如果可用)
        try:
            from export.word_report import WordReportGenerator
            word_gen = WordReportGenerator(full_project)
            word_path = word_gen.generate()
            assert os.path.exists(word_path)
        except ImportError:
            pass

        # PDF (如果可用)
        try:
            from export.pdf_report import PDFReportGenerator
            pdf_gen = PDFReportGenerator(full_project)
            pdf_path = pdf_gen.generate()
            assert os.path.exists(pdf_path)
        except ImportError:
            pass
