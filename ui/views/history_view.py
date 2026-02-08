"""
History view - Project history list with table layout.
"""
import os
import subprocess
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QCursor

from models.project import Project, ProjectManager, ProjectStatus
from ui.design.tokens import Tokens


class HistoryRow(QFrame):
    """Single row in the history table."""

    report_requested = pyqtSignal(Project)
    folder_requested = pyqtSignal(Project)

    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self._init_ui()

    def _init_ui(self):
        """Initialize row UI."""
        c = Tokens.colors
        f = Tokens.fonts

        self.setFixedHeight(56)
        self.setStyleSheet(f"""
            HistoryRow {{
                background-color: transparent;
                border: none;
                border-bottom: 1px solid {c.BORDER};
            }}
            HistoryRow:hover {{
                background-color: rgba(0, 0, 0, 0.02);
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(0)

        # Project name
        name_label = QLabel(self.project.name)
        name_font = QFont()
        name_font.setFamilies(["SF Pro Text", "PingFang SC"])
        name_font.setPointSize(14)
        name_font.setWeight(QFont.Weight.Medium)
        name_label.setFont(name_font)
        name_label.setStyleSheet(f"color: {c.TEXT_PRIMARY}; background: transparent; border: none;")
        name_label.setFixedWidth(300)
        layout.addWidget(name_label)

        # Page count
        pages_label = QLabel(str(self.project.total_pages))
        pages_font = QFont()
        pages_font.setFamilies(["SF Mono", "Menlo"])
        pages_font.setPointSize(13)
        pages_label.setFont(pages_font)
        pages_label.setStyleSheet(f"color: {c.TEXT_PRIMARY}; background: transparent; border: none;")
        pages_label.setFixedWidth(80)
        layout.addWidget(pages_label)

        # Match count
        match_count = self.project.total_matches
        if self.project.status == ProjectStatus.COMPLETED and match_count > 0:
            matches_label = QLabel(str(match_count))
            matches_font = QFont()
            matches_font.setFamilies(["SF Mono", "Menlo"])
            matches_font.setPointSize(13)
            matches_font.setWeight(QFont.Weight.DemiBold)
            matches_label.setFont(matches_font)
            matches_label.setStyleSheet(f"color: {c.SUCCESS}; background: transparent; border: none;")
        else:
            matches_label = QLabel("—")
            matches_font = QFont()
            matches_font.setFamilies(["SF Mono", "Menlo"])
            matches_font.setPointSize(13)
            matches_label.setFont(matches_font)
            matches_label.setStyleSheet(f"color: {c.TEXT_QUATERNARY}; background: transparent; border: none;")
        matches_label.setFixedWidth(80)
        layout.addWidget(matches_label)

        # Date
        date_label = QLabel(self._format_date(self.project.updated_at))
        date_font = QFont()
        date_font.setFamilies(["SF Pro Text"])
        date_font.setPointSize(13)
        date_label.setFont(date_font)
        date_label.setStyleSheet(f"color: {c.TEXT_TERTIARY}; background: transparent; border: none;")
        date_label.setFixedWidth(140)
        layout.addWidget(date_label)

        # Status badge
        status_widget = QWidget()
        status_widget.setFixedWidth(100)
        status_widget.setStyleSheet("background: transparent; border: none;")
        status_layout = QHBoxLayout(status_widget)
        status_layout.setContentsMargins(0, 0, 0, 0)
        status_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        badge = QLabel(self._get_status_text())
        badge_font = QFont()
        badge_font.setFamilies(["SF Pro Text", "PingFang SC"])
        badge_font.setPointSize(12)
        badge.setFont(badge_font)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(self._get_badge_style())
        status_layout.addWidget(badge)
        layout.addWidget(status_widget)

        # Action buttons
        actions_widget = QWidget()
        actions_widget.setStyleSheet("background: transparent; border: none;")
        actions_layout = QHBoxLayout(actions_widget)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(8)

        if self.project.status == ProjectStatus.COMPLETED:
            # View report button
            view_btn = QPushButton("查看")
            view_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            view_btn.setFixedSize(56, 28)
            view_btn_font = QFont()
            view_btn_font.setFamilies(["SF Pro Text", "PingFang SC"])
            view_btn_font.setPointSize(12)
            view_btn.setFont(view_btn_font)
            view_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: {c.INFO};
                    border: 1px solid {c.INFO};
                    border-radius: 6px;
                    padding: 0;
                }}
                QPushButton:hover {{
                    background-color: {c.INFO_LIGHT};
                }}
            """)
            view_btn.clicked.connect(lambda: self.report_requested.emit(self.project))
            actions_layout.addWidget(view_btn)

            # Open folder button
            folder_btn = QPushButton("文件夹")
            folder_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            folder_btn.setFixedSize(56, 28)
            folder_btn.setFont(view_btn_font)
            folder_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: {c.TEXT_TERTIARY};
                    border: 1px solid {c.BORDER};
                    border-radius: 6px;
                    padding: 0;
                }}
                QPushButton:hover {{
                    background-color: rgba(0, 0, 0, 0.03);
                }}
            """)
            folder_btn.clicked.connect(lambda: self.folder_requested.emit(self.project))
            actions_layout.addWidget(folder_btn)

        actions_layout.addStretch()
        layout.addWidget(actions_widget, 1)

    def _get_status_text(self) -> str:
        """Get status display text."""
        status_map = {
            ProjectStatus.COMPLETED: "已完成",
            ProjectStatus.ERROR: "失败",
            ProjectStatus.NEW: "处理中",
        }
        return status_map.get(self.project.status, self.project.status.value)

    def _get_badge_style(self) -> str:
        """Get status badge style."""
        c = Tokens.colors

        if self.project.status == ProjectStatus.COMPLETED:
            bg = c.SUCCESS_LIGHT
            color = "#047857"
        elif self.project.status == ProjectStatus.ERROR:
            bg = "rgba(255,69,58,0.1)"
            color = c.ERROR
        else:
            bg = c.BG_SECONDARY
            color = c.TEXT_TERTIARY

        return f"""
            QLabel {{
                background-color: {bg};
                color: {color};
                padding: 2px 10px;
                border-radius: 10px;
            }}
        """

    def _format_date(self, iso_date: str) -> str:
        """Format ISO date string."""
        try:
            dt = datetime.fromisoformat(iso_date)
            return dt.strftime("%Y-%m-%d")
        except Exception:
            return iso_date[:10] if len(iso_date) >= 10 else iso_date


class HistoryView(QWidget):
    """
    History page with project table.

    Signals:
        report_requested(Project): Emitted when view report is clicked
        project_selected(Project): Emitted when project is selected
    """

    report_requested = pyqtSignal(Project)
    project_selected = pyqtSignal(Project)

    def __init__(self, project_manager: ProjectManager, parent=None):
        super().__init__(parent)
        self.project_manager = project_manager
        self._init_ui()

    def _init_ui(self):
        """Initialize history view UI."""
        c = Tokens.colors
        s = Tokens.spacing
        f = Tokens.fonts
        r = Tokens.radius

        layout = QVBoxLayout(self)
        layout.setContentsMargins(s.CONTENT_PADDING, 40, s.CONTENT_PADDING, 40)
        layout.setSpacing(32)

        # === Header: title + search ===
        header_layout = QHBoxLayout()

        title_label = QLabel("处理历史")
        title_font = QFont()
        title_font.setFamilies(["SF Pro Display", "PingFang SC"])
        title_font.setPointSize(f.SIZE_2XL)
        title_font.setWeight(QFont.Weight.DemiBold)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {c.TEXT_PRIMARY};")
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        # Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索项目...")
        self.search_box.setFixedSize(240, 36)
        self.search_box.setStyleSheet(f"""
            QLineEdit {{
                background-color: rgba(255, 255, 255, 0.5);
                border: 1px solid {c.BORDER};
                border-radius: {r.MD}px;
                padding: 0 14px;
                font-size: 13px;
                color: {c.TEXT_PRIMARY};
            }}
            QLineEdit:focus {{
                border-color: {c.INFO};
            }}
            QLineEdit::placeholder {{
                color: {c.TEXT_QUATERNARY};
            }}
        """)
        self.search_box.textChanged.connect(self._on_search)
        header_layout.addWidget(self.search_box)

        layout.addLayout(header_layout)

        # === Table ===
        table_frame = QFrame()
        table_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {c.BG_CARD};
                border: 1px solid {c.BORDER};
                border-radius: {r.BASE}px;
            }}
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        # Table header
        header_row = QFrame()
        header_row.setFixedHeight(44)
        header_row.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(0, 0, 0, 0.02);
                border: none;
                border-bottom: 1px solid {c.BORDER};
                border-top-left-radius: {r.BASE}px;
                border-top-right-radius: {r.BASE}px;
            }}
        """)
        header_row_layout = QHBoxLayout(header_row)
        header_row_layout.setContentsMargins(24, 0, 24, 0)
        header_row_layout.setSpacing(0)

        columns = [
            ("项目名称", 300),
            ("文件数", 80),
            ("匹配数", 80),
            ("日期", 140),
            ("状态", 100),
        ]

        for col_name, col_width in columns:
            col_label = QLabel(col_name)
            col_font = QFont()
            col_font.setFamilies(["SF Pro Text", "PingFang SC"])
            col_font.setPointSize(12)
            col_font.setWeight(QFont.Weight.Medium)
            col_label.setFont(col_font)
            col_label.setStyleSheet(f"color: {c.TEXT_TERTIARY}; background: transparent; border: none;")
            col_label.setFixedWidth(col_width)
            header_row_layout.addWidget(col_label)

        action_label = QLabel("操作")
        action_label.setFont(col_font)
        action_label.setStyleSheet(f"color: {c.TEXT_TERTIARY}; background: transparent; border: none;")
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

        # Load initial data
        self.refresh_history()

    def _on_search(self, text: str):
        """Filter rows by search text."""
        text = text.strip().lower()
        for i in range(self.rows_layout.count()):
            item = self.rows_layout.itemAt(i)
            if item and item.widget():
                row = item.widget()
                if isinstance(row, HistoryRow):
                    visible = not text or text in row.project.name.lower()
                    row.setVisible(visible)

    def refresh_history(self):
        """Reload history data from database."""
        c = Tokens.colors
        f = Tokens.fonts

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
            # Empty state
            empty_label = QLabel("暂无历史记录\n完成项目处理后，记录将显示在这里")
            empty_font = QFont()
            empty_font.setFamilies(["SF Pro Text", "PingFang SC"])
            empty_font.setPointSize(14)
            empty_label.setFont(empty_font)
            empty_label.setStyleSheet(f"color: {c.TEXT_QUATERNARY}; background: transparent;")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setMinimumHeight(200)
            self.rows_layout.addWidget(empty_label)
        else:
            for project in history_projects:
                row = HistoryRow(project)
                row.report_requested.connect(self._on_report_requested)
                row.folder_requested.connect(self._on_folder_requested)
                self.rows_layout.addWidget(row)

    def _on_report_requested(self, project: Project):
        """Handle report view request."""
        self.report_requested.emit(project)

    def _on_folder_requested(self, project: Project):
        """Handle folder open request."""
        from PyQt6.QtWidgets import QMessageBox

        if os.path.exists(project.project_dir):
            subprocess.run(['open', project.project_dir])
        else:
            QMessageBox.warning(
                self, "文件夹不存在",
                f"项目文件夹不存在:\n{project.project_dir}"
            )
