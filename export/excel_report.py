"""
Excel报告生成器
生成Excel格式的匹配报告
"""
import os
from datetime import datetime
from difflib import SequenceMatcher
from typing import List, Dict, Any, Tuple

from models.project import Project
from models.document import DocumentManager, Document
from models.match_result import MatchResultManager, MatchResult


class ExcelReportGenerator:
    """Excel报告生成器"""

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
        生成Excel报告

        Returns:
            报告文件路径
        """
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from openpyxl.utils import get_column_letter

        # 获取数据
        matches: List[MatchResult] = self.match_manager.get_all_matches()
        docs: Dict[int, Document] = {d.id: d for d in self.doc_manager.get_all_documents()}

        # 创建工作簿
        wb: Any = Workbook()

        # 统计表
        self._create_summary_sheet(wb, matches)

        # 匹配详情表
        self._create_matches_sheet(wb, matches, docs)

        # 保存文件
        output_path: str = os.path.join(self.project.output_dir, "report.xlsx")
        os.makedirs(self.project.output_dir, exist_ok=True)
        wb.save(output_path)

        return output_path

    def _calculate_match_length(self, source_text: str, target_text: str) -> int:
        """计算匹配长度"""
        matcher: SequenceMatcher = SequenceMatcher(None, source_text, target_text)
        total: int = 0
        for block in matcher.get_matching_blocks():
            if block.size >= 3:
                total += block.size
        return total

    def _create_summary_sheet(self, wb: Any, matches: List[MatchResult]) -> None:
        """创建统计摘要表"""
        from openpyxl.styles import Font, Alignment, PatternFill

        ws: Any = wb.active
        ws.title = "统计摘要"

        # 标题样式
        title_font: Any = Font(bold=True, size=14)
        header_font: Any = Font(bold=True)
        header_fill: Any = PatternFill(start_color="E8E2D6", end_color="E8E2D6", fill_type="solid")

        # 标题
        ws['A1'] = "古籍引文匹配报告"
        ws['A1'].font = title_font

        ws['A2'] = f"项目: {self.project.name}"
        ws['A3'] = f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        # 统计数据
        ws['A5'] = "匹配统计"
        ws['A5'].font = header_font

        total: int = len(matches)
        high: int = sum(1 for m in matches if m.confidence >= 0.9)
        medium: int = sum(1 for m in matches if 0.6 <= m.confidence < 0.9)
        low: int = sum(1 for m in matches if 0.35 <= m.confidence < 0.6)

        stats: List[Tuple[str, int]] = [
            ("总匹配数", total),
            ("高置信度 (>=90%)", high),
            ("中置信度 (60%-90%)", medium),
            ("低置信度 (35%-60%)", low),
        ]

        for i, (label, value) in enumerate(stats, 7):
            ws[f'A{i}'] = label
            ws[f'B{i}'] = value

        # 按匹配类型统计
        ws['A12'] = "按匹配类型统计"
        ws['A12'].font = header_font

        type_counts: Dict[str, int] = {}
        for m in matches:
            t: str = m.match_type
            type_counts[t] = type_counts.get(t, 0) + 1

        type_labels: Dict[str, str] = {'whoosh': '索引匹配', 'simhash': '哈希匹配', 'combined': '综合匹配'}
        for i, (t, count) in enumerate(type_counts.items(), 14):
            ws[f'A{i}'] = type_labels.get(t, t)
            ws[f'B{i}'] = count

        # 调整列宽
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15

    def _create_matches_sheet(self, wb: Any, matches: List[MatchResult], docs: Dict[int, Document]) -> None:
        """创建匹配详情表"""
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from openpyxl.utils import get_column_letter

        ws: Any = wb.create_sheet("匹配详情")

        # 样式
        header_font: Any = Font(bold=True)
        header_fill: Any = PatternFill(start_color="E8E2D6", end_color="E8E2D6", fill_type="solid")
        border: Any = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # 表头
        headers: List[str] = [
            "序号", "匹配类型", "置信度", "匹配字数",
            "原书页码", "原书文本",
            "古籍文档", "古籍页码", "古籍文本"
        ]

        for col, header in enumerate(headers, 1):
            cell: Any = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.border = border
            cell.alignment = Alignment(horizontal='center', vertical='center')

        # 数据
        type_labels: Dict[str, str] = {'whoosh': '索引', 'simhash': '哈希', 'combined': '综合'}

        for row, m in enumerate(matches, 2):
            target_doc: Any = docs.get(m.target_doc_id)
            target_name: str = target_doc.display_name if target_doc else f"文档{m.target_doc_id}"

            match_length: int = self._calculate_match_length(m.source_text, m.target_text)

            data: List[Any] = [
                row - 1,
                type_labels.get(m.match_type, m.match_type),
                f"{m.confidence * 100:.1f}%",
                match_length,
                m.source_page,
                m.source_text[:100],
                target_name,
                m.target_page,
                m.target_text[:100],
            ]

            for col, value in enumerate(data, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.border = border
                cell.alignment = Alignment(vertical='center', wrap_text=True)

        # 调整列宽
        col_widths: List[int] = [6, 8, 8, 8, 8, 40, 20, 8, 40]
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        # 冻结首行
        ws.freeze_panes = 'A2'
