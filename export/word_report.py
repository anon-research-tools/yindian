"""
Word报告生成器
生成Word格式的正式报告
"""
import os
from datetime import datetime
from difflib import SequenceMatcher
from typing import List, Dict, Any, Optional, Tuple

from models.project import Project
from models.document import DocumentManager, Document
from models.match_result import MatchResultManager, MatchResult


class WordReportGenerator:
    """Word报告生成器"""

    project: Project
    doc_manager: DocumentManager
    match_manager: MatchResultManager

    def __init__(self, project: Project) -> None:
        """
        初始化报告生成器

        Args:
            project: 项目对象
        """
        self.project = project
        self.doc_manager = DocumentManager(project.db_path)
        self.match_manager = MatchResultManager(project.db_path)

    def generate(self) -> str:
        """
        生成Word报告

        Returns:
            报告文件路径
        """
        from docx import Document as DocxDocument
        from docx.shared import Inches, Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.enum.table import WD_TABLE_ALIGNMENT

        # 获取数据
        matches: List[MatchResult] = self.match_manager.get_all_matches()
        docs: Dict[int, Document] = {d.id: d for d in self.doc_manager.get_all_documents()}

        # 创建文档
        doc: Any = DocxDocument()

        # 设置样式
        self._setup_styles(doc)

        # 封面
        self._add_cover(doc)

        # 目录占位
        doc.add_page_break()
        doc.add_heading("目录", level=1)
        doc.add_paragraph("（请在Word中更新目录）")

        # 统计摘要
        doc.add_page_break()
        self._add_summary(doc, matches)

        # 匹配详情
        doc.add_page_break()
        self._add_matches(doc, matches, docs)

        # 保存文件
        output_path: str = os.path.join(self.project.output_dir, "report.docx")
        os.makedirs(self.project.output_dir, exist_ok=True)
        doc.save(output_path)

        return output_path

    def _setup_styles(self, doc: Any) -> None:
        """设置文档样式"""
        from docx.shared import Pt

        # 设置默认字体
        style: Any = doc.styles['Normal']
        font: Any = style.font
        font.name = 'Songti SC'
        font.size = Pt(11)

    def _add_cover(self, doc: Any) -> None:
        """添加封面"""
        from docx.shared import Pt
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        # 空行
        for _ in range(6):
            doc.add_paragraph()

        # 标题
        title: Any = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run: Any = title.add_run("古籍引文匹配报告")
        run.font.size = Pt(28)
        run.font.bold = True

        doc.add_paragraph()

        # 副标题
        subtitle: Any = doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = subtitle.add_run(self.project.name)
        run.font.size = Pt(18)

        # 空行
        for _ in range(8):
            doc.add_paragraph()

        # 生成信息
        info: Any = doc.add_paragraph()
        info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        info.add_run(f"生成时间: {datetime.now().strftime('%Y年%m月%d日')}")

        doc.add_paragraph()

        system_info: Any = doc.add_paragraph()
        system_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        system_info.add_run("引典 - 古籍引文匹配系统")

    def _add_summary(self, doc: Any, matches: List[MatchResult]) -> None:
        """添加统计摘要"""
        doc.add_heading("一、统计摘要", level=1)

        # 基本统计
        doc.add_heading("1.1 匹配概况", level=2)

        total: int = len(matches)
        high: int = sum(1 for m in matches if m.confidence >= 0.9)
        medium: int = sum(1 for m in matches if 0.6 <= m.confidence < 0.9)
        low: int = sum(1 for m in matches if 0.35 <= m.confidence < 0.6)

        # 创建表格
        table: Any = doc.add_table(rows=5, cols=2)
        table.style = 'Table Grid'

        data: List[Tuple[str, str]] = [
            ("统计项目", "数量"),
            ("总匹配数", str(total)),
            ("高置信度 (>=90%)", str(high)),
            ("中置信度 (60%-90%)", str(medium)),
            ("低置信度 (35%-60%)", str(low)),
        ]

        for i, (label, value) in enumerate(data):
            table.cell(i, 0).text = label
            table.cell(i, 1).text = value

        doc.add_paragraph()

        # 匹配类型统计
        doc.add_heading("1.2 匹配类型分布", level=2)

        type_counts: Dict[str, int] = {}
        for m in matches:
            t: str = m.match_type
            type_counts[t] = type_counts.get(t, 0) + 1

        type_labels: Dict[str, str] = {'whoosh': '索引匹配', 'simhash': '哈希匹配', 'combined': '综合匹配'}

        table = doc.add_table(rows=len(type_counts) + 1, cols=2)
        table.style = 'Table Grid'

        table.cell(0, 0).text = "匹配类型"
        table.cell(0, 1).text = "数量"

        for i, (t, count) in enumerate(type_counts.items(), 1):
            table.cell(i, 0).text = type_labels.get(t, t)
            table.cell(i, 1).text = str(count)

    def _add_matches(self, doc: Any, matches: List[MatchResult], docs: Dict[int, Document]) -> None:
        """添加匹配详情"""
        doc.add_heading("二、匹配详情", level=1)

        # 按页码分组
        matches_by_page: Dict[int, List[MatchResult]] = {}
        for m in matches:
            page: int = m.source_page
            if page not in matches_by_page:
                matches_by_page[page] = []
            matches_by_page[page].append(m)

        type_labels: Dict[str, str] = {'whoosh': '索引', 'simhash': '哈希', 'combined': '综合'}

        for page in sorted(matches_by_page.keys()):
            page_matches: List[MatchResult] = matches_by_page[page]

            doc.add_heading(f"原书第 {page} 页", level=2)

            # 每页显示前10条
            for m in sorted(page_matches, key=lambda x: x.confidence, reverse=True)[:10]:
                target_doc: Optional[Document] = docs.get(m.target_doc_id)
                target_name: str = target_doc.display_name if target_doc else f"文档{m.target_doc_id}"

                # 匹配信息
                p: Any = doc.add_paragraph()
                p.add_run(f"[{type_labels.get(m.match_type, m.match_type)}] ").bold = True
                p.add_run(f"置信度: {m.confidence * 100:.1f}% | ")
                p.add_run(f"目标: {target_name} 第{m.target_page}页")

                # 原文
                p = doc.add_paragraph()
                p.add_run("原文: ").bold = True
                p.add_run(m.source_text[:150] + ("..." if len(m.source_text) > 150 else ""))

                # 匹配文本
                p = doc.add_paragraph()
                p.add_run("匹配: ").bold = True
                p.add_run(m.target_text[:150] + ("..." if len(m.target_text) > 150 else ""))

                doc.add_paragraph()  # 空行分隔
