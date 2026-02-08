"""
PDF报告导出模块
基于HTML报告生成PDF文件
"""
import os
from datetime import datetime
from html import escape
from typing import List, Dict, Optional

from models.project import Project
from models.document import DocumentManager, Document
from models.match_result import MatchResultManager, MatchResult
from export.highlight_utils import (
    find_matching_spans,
    highlight_text,
    calculate_match_length,
)

# Try to import weasyprint
try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False


def is_pdf_export_available() -> bool:
    """检查PDF导出是否可用"""
    return WEASYPRINT_AVAILABLE


class PDFReportGenerator:
    """PDF报告生成器"""

    # 置信度阈值
    HIGH_CONFIDENCE = 0.9
    MEDIUM_CONFIDENCE = 0.6

    def __init__(self, project: Project):
        """
        初始化报告生成器

        Args:
            project: 项目对象
        """
        self.project = project
        self.doc_manager = DocumentManager(project.db_path)
        self.match_manager = MatchResultManager(project.db_path)

    def generate(
        self,
        page_size: str = "A4",
        include_low_confidence: bool = True
    ) -> str:
        """
        生成PDF报告

        Args:
            page_size: 页面大小 (A4, Letter)
            include_low_confidence: 是否包含低置信度匹配

        Returns:
            报告文件路径

        Raises:
            ImportError: 如果weasyprint未安装
            Exception: 如果生成失败
        """
        if not WEASYPRINT_AVAILABLE:
            raise ImportError(
                "weasyprint 未安装，无法导出PDF。\n"
                "请运行: pip install weasyprint"
            )

        # 获取数据
        matches = self.match_manager.get_all_matches()
        stats = self.match_manager.get_match_statistics()
        docs = {d.id: d for d in self.doc_manager.get_all_documents()}

        # Filter matches if needed
        if not include_low_confidence:
            matches = [m for m in matches if m.confidence >= self.MEDIUM_CONFIDENCE]

        # Generate HTML content
        html_content = self._generate_html(matches, stats, docs)

        # CSS for PDF
        css = CSS(string=self._get_pdf_css(page_size))

        # Output path
        output_path = os.path.join(self.project.output_dir, "report.pdf")
        os.makedirs(self.project.output_dir, exist_ok=True)

        # Convert HTML to PDF
        HTML(string=html_content).write_pdf(output_path, stylesheets=[css])

        return output_path

    def _generate_html(
        self,
        matches: List[MatchResult],
        stats: Dict,
        docs: Dict[int, Document]
    ) -> str:
        """生成HTML内容"""
        total = stats['total']
        high = stats['high_confidence']
        medium = stats['medium_confidence']
        low = stats['low_confidence']

        # Sort matches by confidence
        sorted_matches = sorted(matches, key=lambda x: x.confidence, reverse=True)

        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="utf-8">
    <title>古籍引文匹配报告 - {escape(self.project.name)}</title>
</head>
<body>
    <header class="report-header">
        <h1>古籍引文匹配报告</h1>
        <p class="subtitle">{escape(self.project.name)}</p>
        <p class="date">生成时间: {datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")}</p>
    </header>

    <section class="summary">
        <h2>统计概览</h2>
        <table class="stats-table">
            <tr>
                <th>项目</th>
                <th>数量</th>
            </tr>
            <tr>
                <td>总匹配数</td>
                <td>{total:,}</td>
            </tr>
            <tr>
                <td>高置信度 (≥90%)</td>
                <td class="high">{high:,}</td>
            </tr>
            <tr>
                <td>中置信度 (60%-90%)</td>
                <td class="medium">{medium:,}</td>
            </tr>
            <tr>
                <td>低置信度 (<60%)</td>
                <td class="low">{low:,}</td>
            </tr>
        </table>
    </section>

    <section class="matches">
        <h2>匹配详情</h2>
'''

        for idx, m in enumerate(sorted_matches, 1):
            confidence = m.confidence
            match_length = calculate_match_length(m.source_text, m.target_text)

            if confidence >= self.HIGH_CONFIDENCE:
                level_class = 'high-confidence'
                level_text = '高'
            elif confidence >= self.MEDIUM_CONFIDENCE:
                level_class = 'medium-confidence'
                level_text = '中'
            else:
                level_class = 'low-confidence'
                level_text = '低'

            # Get document name
            target_doc = docs.get(m.target_doc_id)
            target_name = target_doc.display_name if target_doc else f"文档{m.target_doc_id}"

            # Highlight source text
            source_spans, target_spans = find_matching_spans(m.source_text, m.target_text)
            source_highlighted = highlight_text(m.source_text, source_spans, 200)

            html += f'''
        <div class="match-card {level_class}">
            <div class="card-header">
                <span class="match-number">#{idx}</span>
                <span class="confidence">{confidence:.1%} ({level_text})</span>
                <span class="match-length">{match_length}字</span>
            </div>
            <div class="location">
                <span>原书第{m.source_page}页</span>
                <span class="arrow">→</span>
                <span>{escape(target_name)} 第{m.target_page}页</span>
            </div>
            <div class="card-body">
                <div class="text-block source">
                    <div class="text-label">原书文本</div>
                    <div class="text-content">{source_highlighted}</div>
                </div>
                <div class="text-block target">
                    <div class="text-label">古籍文本</div>
                    <div class="text-content">{escape(m.target_text)}</div>
                </div>
            </div>
        </div>
'''

        html += '''
    </section>

    <footer class="report-footer">
        <p>引典 - 古籍引文匹配系统</p>
    </footer>
</body>
</html>
'''

        return html

    def _get_pdf_css(self, page_size: str) -> str:
        """获取PDF CSS样式"""
        return f'''
@page {{
    size: {page_size};
    margin: 2cm;
    @bottom-center {{
        content: "第 " counter(page) " 页";
        font-size: 10pt;
        color: #666;
    }}
}}

body {{
    font-family: "PingFang SC", "Microsoft YaHei", "SimSun", sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #333;
}}

.report-header {{
    text-align: center;
    margin-bottom: 30px;
    padding-bottom: 20px;
    border-bottom: 2px solid #c13d2e;
}}

.report-header h1 {{
    font-size: 24pt;
    color: #1a1a1a;
    margin-bottom: 8px;
    letter-spacing: 0.1em;
}}

.report-header .subtitle {{
    font-size: 14pt;
    color: #666;
    margin-bottom: 5px;
}}

.report-header .date {{
    font-size: 10pt;
    color: #888;
}}

h2 {{
    font-size: 14pt;
    color: #333;
    border-bottom: 1px solid #ddd;
    padding-bottom: 8px;
    margin-top: 25px;
    margin-bottom: 15px;
}}

.summary {{
    margin-bottom: 30px;
}}

.stats-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 15px 0;
}}

.stats-table th,
.stats-table td {{
    border: 1px solid #ddd;
    padding: 10px 15px;
    text-align: left;
}}

.stats-table th {{
    background: #f5f5f5;
    font-weight: 600;
}}

.stats-table td.high {{
    color: #22a06b;
    font-weight: 600;
}}

.stats-table td.medium {{
    color: #c9a55c;
    font-weight: 600;
}}

.stats-table td.low {{
    color: #8a8a8a;
}}

.match-card {{
    border: 1px solid #ddd;
    margin: 15px 0;
    page-break-inside: avoid;
    background: #fff;
}}

.match-card.high-confidence {{
    border-left: 4px solid #22a06b;
}}

.match-card.medium-confidence {{
    border-left: 4px solid #c9a55c;
}}

.match-card.low-confidence {{
    border-left: 4px solid #9CA3AF;
}}

.card-header {{
    background: #f9f9f9;
    padding: 10px 15px;
    border-bottom: 1px solid #eee;
    display: flex;
    gap: 15px;
}}

.match-number {{
    font-weight: 600;
    color: #666;
}}

.confidence {{
    font-weight: 600;
}}

.high-confidence .confidence {{
    color: #22a06b;
}}

.medium-confidence .confidence {{
    color: #c9a55c;
}}

.low-confidence .confidence {{
    color: #9CA3AF;
}}

.match-length {{
    color: #888;
    font-size: 10pt;
}}

.location {{
    padding: 8px 15px;
    background: #fafafa;
    font-size: 10pt;
    color: #666;
}}

.location .arrow {{
    margin: 0 8px;
    color: #999;
}}

.card-body {{
    padding: 15px;
}}

.text-block {{
    margin-bottom: 12px;
}}

.text-block:last-child {{
    margin-bottom: 0;
}}

.text-label {{
    font-size: 9pt;
    color: #888;
    margin-bottom: 5px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}

.text-content {{
    font-size: 11pt;
    line-height: 1.8;
    color: #333;
}}

.source .text-content {{
    background: #fffef5;
    padding: 10px;
    border: 1px solid #f0eed8;
}}

.target .text-content {{
    background: #f5f9f7;
    padding: 10px;
    border: 1px solid #e0ebe5;
}}

mark {{
    background: rgba(201, 165, 92, 0.4);
    color: #1a1a1a;
    padding: 1px 2px;
}}

.report-footer {{
    margin-top: 40px;
    padding-top: 20px;
    border-top: 1px solid #ddd;
    text-align: center;
    font-size: 10pt;
    color: #888;
}}
'''
