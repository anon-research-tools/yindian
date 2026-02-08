"""
引典 - 报告导出模块
"""
from .html_report import (
    HTMLReportGenerator,
    get_available_templates,
    get_template_display_names,
    get_jinja_env,
    JINJA2_AVAILABLE,
)
from .excel_report import ExcelReportGenerator
from .word_report import WordReportGenerator
from .pdf_report import PDFReportGenerator, is_pdf_export_available
from .highlight_utils import (
    find_matching_spans,
    find_matching_line_indices,
    highlight_text,
    highlight_single_line,
    highlight_text_by_lines,
    highlight_ocr_lines_with_target,
    calculate_match_length,
)

__all__ = [
    "HTMLReportGenerator",
    "get_available_templates",
    "get_template_display_names",
    "get_jinja_env",
    "JINJA2_AVAILABLE",
    "ExcelReportGenerator",
    "WordReportGenerator",
    "PDFReportGenerator",
    "is_pdf_export_available",
    "find_matching_spans",
    "find_matching_line_indices",
    "highlight_text",
    "highlight_single_line",
    "highlight_text_by_lines",
    "highlight_ocr_lines_with_target",
    "calculate_match_length",
]
