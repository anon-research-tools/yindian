"""
History Page - 历史记录页面（表格布局）
基于 Pencil 设计：表格 + 统计卡片
"""
import os
import subprocess
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QLineEdit,
)
from PyQt6.QtCore import Qt, pyqtSignal, QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QColor

from models.project import Project, ProjectManager, ProjectStatus
from ui.styles import fonts
from ui.styles.theme_manager import ThemeManager
from core.logging_config import get_logger

logger = get_logger("history_page")


class HistoryRow(QFrame):
    """表格行组件"""
    report_requested = pyqtSignal(Project)
    folder_requested = pyqtSignal(Project)

    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.theme = ThemeManager()
        self._is_hovered = False
        self._init_ui()
        self._setup_animations()

    def _setup_animations(self):
        self.bg_anim = QVariantAnimation(self)
        self.bg_anim.setDuration(150)
        self.bg_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.bg_anim.valueChanged.connect(self._update_bg)

    def _update_bg(self, color: QColor):
        rgba = f"rgba({color.red()}, {color.green()}, {color.blue()}, {color.alpha()})"
        self.setStyleSheet(f"""
            HistoryRow {{
                background-color: {rgba};
                border: none;
                border-bottom: 1px solid rgba(0, 0, 0, 0.06);
            }}
        """)

    def _init_ui(self):
        self.setFixedHeight(56)
        self.setStyleSheet("""
            HistoryRow {
                background-color: transparent;
                border: none;
                border-bottom: 1px solid rgba(0, 0, 0, 0.06);
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(0)

        # 项目名称 (flex)
        name_label = QLabel(self.project.name)
        name_label.setFont(fonts.get_ui_font('body', 500))
        name_label.setStyleSheet("color: #1D1D1F; background: transparent;")
        name_label.setFixedWidth(300)
        layout.addWidget(name_label)

        # 文件数
        files_label = QLabel(str(self.project.total_pages))
        files_label.setFont(QFont("Space Grotesk", 13))
        files_label.setStyleSheet("color: #1D1D1F; background: transparent;")
        files_label.setFixedWidth(80)
        layout.addWidget(files_label)

        # 匹配数
        match_count = self.project.total_matches
        if self.project.status == ProjectStatus.COMPLETED and match_count > 0:
            matches_label = QLabel(str(match_count))
            matches_label.setFont(QFont("Space Grotesk", 13, QFont.Weight.DemiBold))
            matches_label.setStyleSheet("color: #22C55E; background: transparent;")
        else:
            matches_label = QLabel("—")
            matches_label.setFont(QFont("Space Grotesk", 13))
            matches_label.setStyleSheet("color: #B0B0B0; background: transparent;")
        matches_label.setFixedWidth(80)
        layout.addWidget(matches_label)

        # 日期
        date_label = QLabel(self._format_date(self.project.updated_at))
        date_label.setFont(fonts.font_small())
        date_label.setStyleSheet("color: #86868B; background: transparent;")
        date_label.setFixedWidth(140)
        layout.addWidget(date_label)

        # 状态
        status_widget = QWidget()
        status_widget.setFixedWidth(100)
        status_widget.setStyleSheet("background: transparent;")
        status_layout = QHBoxLayout(status_widget)
        status_layout.setContentsMargins(0, 0, 0, 0)
        status_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        badge = QLabel(self._get_status_text())
        badge.setFont(fonts.font_small())
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(self._get_badge_style())
        status_layout.addWidget(badge)
        layout.addWidget(status_widget)

        # 操作按钮
        actions_widget = QWidget()
        actions_widget.setStyleSheet("background: transparent;")
        actions_layout = QHBoxLayout(actions_widget)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(8)

        if self.project.status == ProjectStatus.COMPLETED:
            view_btn = QPushButton("查看")
            view_btn.setFont(fonts.font_small())
            view_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            view_btn.setFixedSize(56, 28)
            view_btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #3B82F6;
                    border: 1px solid #3B82F6;
                    border-radius: 6px;
                    padding: 0;
                }
                QPushButton:hover {
                    background-color: #EFF6FF;
                }
            """)
            view_btn.clicked.connect(lambda: self.report_requested.emit(self.project))
            actions_layout.addWidget(view_btn)

            folder_btn = QPushButton("文件夹")
            folder_btn.setFont(fonts.font_small())
            folder_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            folder_btn.setFixedSize(56, 28)
            folder_btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #86868B;
                    border: 1px solid rgba(0, 0, 0, 0.06);
                    border-radius: 6px;
                    padding: 0;
                }
                QPushButton:hover {
                    background-color: rgba(0, 0, 0, 0.03);
                }
            """)
            folder_btn.clicked.connect(lambda: self.folder_requested.emit(self.project))
            actions_layout.addWidget(folder_btn)

        actions_layout.addStretch()
        layout.addWidget(actions_widget, 1)

    def _get_status_text(self) -> str:
        status_map = {
            ProjectStatus.COMPLETED: "已完成",
            ProjectStatus.ERROR: "失败",
            ProjectStatus.NEW: "处理中",
        }
        return status_map.get(self.project.status, self.project.status.value)

    def _get_badge_style(self) -> str:
        if self.project.status == ProjectStatus.COMPLETED:
            bg = "#DEF7EC"
            color = "#047857"
        elif self.project.status == ProjectStatus.ERROR:
            bg = "#FEE2E2"
            color = "#DC2626"
        else:
            bg = "#F5F5F5"
            color = "#86868B"
        return f"""
            QLabel {{
                background-color: {bg};
                color: {color};
                padding: 2px 10px;
                border-radius: 10px;
                font-size: 12px;
            }}
        """

    def _format_date(self, iso_date: str) -> str:
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(iso_date)
            return dt.strftime("%Y-%m-%d")
        except:
            return iso_date[:10]

    def enterEvent(self, event):
        if not self._is_hovered:
            self._is_hovered = True
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor(0, 0, 0, 0))
            self.bg_anim.setEndValue(QColor(0, 0, 0, 8))
            self.bg_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self._is_hovered:
            self._is_hovered = False
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor(0, 0, 0, 8))
            self.bg_anim.setEndValue(QColor(0, 0, 0, 0))
            self.bg_anim.start()
        super().leaveEvent(event)


class StatCard(QFrame):
    """统计卡片"""
    def __init__(self, label: str, value: str, color: str = "#0D0D0D", parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            StatCard {
                background-color: #FFFFFF;
                border: 1px solid #E8E8E8;
                border-radius: 0;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(8)

        label_w = QLabel(label)
        label_w.setFont(fonts.font_small())
        label_w.setStyleSheet("color: #7A7A7A; background: transparent;")
        layout.addWidget(label_w)

        value_w = QLabel(value)
        value_w.setFont(QFont("Space Grotesk", 28, QFont.Weight.DemiBold))
        value_w.setStyleSheet(f"color: {color}; background: transparent; letter-spacing: -1px;")
        layout.addWidget(value_w)

        layout.addStretch()


class HistoryPage(QWidget):
    """历史记录页面 - 表格布局"""
    report_requested = pyqtSignal(Project)
    project_selected = pyqtSignal(Project)

    def __init__(self, project_manager: ProjectManager, parent=None):
        super().__init__(parent)
        self.project_manager = project_manager
        self.theme = ThemeManager()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(48, 40, 48, 40)  # Pencil: [40, 48] → top/bottom 40, left/right 48
        layout.setSpacing(32)

        # === Header: title + search ===
        header_layout = QHBoxLayout()

        title_label = QLabel("处理历史")
        title_label.setFont(QFont("Space Grotesk", 28, QFont.Weight.DemiBold))
        title_label.setStyleSheet("color: #1D1D1F;")
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        # Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索项目...")
        self.search_box.setFixedSize(240, 36)
        self.search_box.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.5);
                border: 1px solid rgba(0, 0, 0, 0.06);
                border-radius: 8px;
                padding: 0 14px;
                font-size: 13px;
                color: #1D1D1F;
            }
            QLineEdit:focus {
                border-color: #3B82F6;
            }
            QLineEdit::placeholder {
                color: #AEAEB2;
            }
        """)
        self.search_box.textChanged.connect(self._on_search)
        header_layout.addWidget(self.search_box)

        layout.addLayout(header_layout)

        # === Table ===
        table_frame = QFrame()
        table_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.72);
                border: 1px solid rgba(0, 0, 0, 0.06);
                border-radius: 12px;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        # Table header
        header_row = QFrame()
        header_row.setFixedHeight(44)
        header_row.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 0, 0, 0.02);
                border: none;
                border-bottom: 1px solid rgba(0, 0, 0, 0.06);
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
        """)
        header_row_layout = QHBoxLayout(header_row)
        header_row_layout.setContentsMargins(24, 0, 24, 0)
        header_row_layout.setSpacing(0)

        columns = [
            ("项目名称", 300), ("文件数", 80), ("匹配数", 80),
            ("日期", 140), ("状态", 100)
        ]
        for col_name, col_width in columns:
            col_label = QLabel(col_name)
            col_label.setFont(QFont("Inter Variable", 12, QFont.Weight.Medium))
            col_label.setStyleSheet("color: #86868B; background: transparent;")
            col_label.setFixedWidth(col_width)
            header_row_layout.addWidget(col_label)

        action_label = QLabel("操作")
        action_label.setFont(QFont("Inter Variable", 12, QFont.Weight.Medium))
        action_label.setStyleSheet("color: #86868B; background: transparent;")
        header_row_layout.addWidget(action_label, 1)

        table_layout.addWidget(header_row)

        # Scrollable rows area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        self.rows_container = QWidget()
        self.rows_container.setStyleSheet("background: transparent;")
        self.rows_layout = QVBoxLayout(self.rows_container)
        self.rows_layout.setContentsMargins(0, 0, 0, 0)
        self.rows_layout.setSpacing(0)
        self.rows_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.rows_container)
        table_layout.addWidget(scroll, 1)

        layout.addWidget(table_frame, 1)

        # Load data
        self.refresh_history()

    def _on_search(self, text: str):
        """搜索过滤"""
        text = text.strip().lower()
        for i in range(self.rows_layout.count()):
            item = self.rows_layout.itemAt(i)
            if item and item.widget():
                row = item.widget()
                if isinstance(row, HistoryRow):
                    visible = not text or text in row.project.name.lower()
                    row.setVisible(visible)

    def refresh_history(self):
        """刷新历史记录"""
        # Clear existing rows
        while self.rows_layout.count():
            item = self.rows_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Load projects
        projects = self.project_manager.list_projects()
        history_projects = [
            p for p in projects
            if p.status in [ProjectStatus.COMPLETED, ProjectStatus.ERROR]
        ]

        if not history_projects:
            empty_label = QLabel("暂无历史记录\n完成项目处理后，记录将显示在这里")
            empty_label.setFont(fonts.font_body())
            empty_label.setStyleSheet("color: #B0B0B0; background: transparent;")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setMinimumHeight(200)
            self.rows_layout.addWidget(empty_label)
        else:
            for project in history_projects:
                row = HistoryRow(project)
                row.report_requested.connect(self._on_report_requested)
                row.folder_requested.connect(self._on_folder_requested)
                self.rows_layout.addWidget(row)

        # Stats removed - frosted glass design

    def _update_stats(self, projects: list):
        """更新统计卡片"""
        # Clear old stats
        while self.stats_layout.count():
            item = self.stats_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        total_projects = len(projects)
        total_matches = sum(p.total_matches for p in projects)
        total_files = sum(p.total_pages for p in projects)

        card1 = StatCard("总项目数", str(total_projects))
        card2 = StatCard("总匹配数", str(total_matches), "#22C55E")
        card3 = StatCard("处理文件", str(total_files))

        self.stats_layout.addWidget(card1)
        self.stats_layout.addWidget(card2)
        self.stats_layout.addWidget(card3)

    def _on_report_requested(self, project: Project):
        self.report_requested.emit(project)

    def _on_folder_requested(self, project: Project):
        if os.path.exists(project.project_dir):
            subprocess.run(['open', project.project_dir])
            logger.info(f"打开文件夹: {project.project_dir}")
        else:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(
                self, "文件夹不存在",
                f"项目文件夹不存在:\n{project.project_dir}"
            )
