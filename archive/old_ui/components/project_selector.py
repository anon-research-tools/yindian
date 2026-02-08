"""
Project Selector Component
A dropdown selector for choosing and managing projects
"""
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QComboBox, QFrame, QMenu, QStyledItemDelegate, QStyle
)
from PyQt6.QtCore import pyqtSignal, Qt, QSize
from PyQt6.QtGui import QAction, QPainter, QColor, QIcon

from models.project import Project, ProjectStatus
from core.recent_projects import get_recent_projects_manager, RecentProject


class ProjectItemDelegate(QStyledItemDelegate):
    """Custom delegate for project items in combo box"""

    def paint(self, painter, option, index):
        """Paint the item"""
        painter.save()

        # Get data
        project = index.data(Qt.ItemDataRole.UserRole)

        # Background
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, QColor('#F1F3F5'))
        elif option.state & QStyle.StateFlag.State_MouseOver:
            painter.fillRect(option.rect, QColor('#F8F9FA'))

        # Status indicator - Updated to red theme
        status_colors = {
            ProjectStatus.NEW: '#ADB5BD',
            ProjectStatus.EXTRACTING: '#DC2626',
            ProjectStatus.OCR_RUNNING: '#DC2626',
            ProjectStatus.INDEXING: '#DC2626',
            ProjectStatus.MATCHING: '#DC2626',
            ProjectStatus.COMPLETED: '#22C55E',
            ProjectStatus.ERROR: '#EF4444',
        }

        if project:
            color = QColor(status_colors.get(project.status, '#ADB5BD'))
            indicator_rect = option.rect.adjusted(12, 0, 0, 0)
            indicator_rect.setWidth(8)
            indicator_rect.setHeight(8)
            indicator_rect.moveCenter(option.rect.adjusted(16, 0, 0, 0).center())
            indicator_rect.moveLeft(12)
            painter.setBrush(color)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(indicator_rect)

        # Text
        text_rect = option.rect.adjusted(28, 0, -8, 0)
        painter.setPen(QColor('#212529'))

        if project:
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                project.name
            )
        else:
            display_text = index.data(Qt.ItemDataRole.DisplayRole) or ""
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                display_text
            )

        painter.restore()

    def sizeHint(self, option, index):
        """Return the size hint"""
        return QSize(200, 40)


class RecentProjectItemDelegate(QStyledItemDelegate):
    """Custom delegate for recent project items in combo box"""

    def paint(self, painter, option, index):
        """Paint the item"""
        painter.save()

        # Get data
        recent_project = index.data(Qt.ItemDataRole.UserRole)

        # Background
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, QColor('#FEF2F2'))
        elif option.state & QStyle.StateFlag.State_MouseOver:
            painter.fillRect(option.rect, QColor('#FFF5F5'))

        # Clock indicator
        if recent_project:
            indicator_rect = option.rect.adjusted(12, 0, 0, 0)
            indicator_rect.setWidth(8)
            indicator_rect.setHeight(8)
            indicator_rect.moveCenter(option.rect.adjusted(16, 0, 0, 0).center())
            indicator_rect.moveLeft(12)
            painter.setBrush(QColor('#DC2626'))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(indicator_rect)

        # Text
        text_rect = option.rect.adjusted(28, 0, -8, 0)
        painter.setPen(QColor('#212529'))

        if recent_project:
            # Format last accessed time
            try:
                dt = datetime.fromisoformat(recent_project.last_accessed)
                time_str = dt.strftime("%Y-%m-%d %H:%M")
            except:
                time_str = "未知时间"
            display_text = f"{recent_project.name} - 上次访问: {time_str}"
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                display_text
            )
        else:
            display_text = index.data(Qt.ItemDataRole.DisplayRole) or ""
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                display_text
            )

        painter.restore()

    def sizeHint(self, option, index):
        """Return the size hint"""
        return QSize(280, 36)


class ProjectSelector(QWidget):
    """A dropdown selector for projects"""

    project_selected = pyqtSignal(object)  # Project or None
    new_project_requested = pyqtSignal()
    recent_project_selected = pyqtSignal(str)  # path to recent project

    def __init__(self, parent=None):
        super().__init__(parent)

        self._projects = []
        self._current_project = None
        self._recent_manager = get_recent_projects_manager()

        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Recent projects combo box
        self.recent_combo = QComboBox()
        self.recent_combo.setMinimumWidth(180)
        self.recent_combo.setMinimumHeight(40)
        self.recent_combo.setItemDelegate(RecentProjectItemDelegate())
        self.recent_combo.currentIndexChanged.connect(self._on_recent_selection_changed)
        self.recent_combo.setToolTip("最近打开的项目")
        self.recent_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #DC2626;
                border-radius: 6px;
                padding: 4px 8px;
                background-color: white;
            }
            QComboBox:hover {
                border-color: #B91C1C;
            }
            QComboBox::drop-down {
                border: none;
            }
        """)
        layout.addWidget(self.recent_combo)
        self._refresh_recent_projects()

        # Combo box for project selection
        self.combo = QComboBox()
        self.combo.setMinimumWidth(200)
        self.combo.setMinimumHeight(40)
        self.combo.setItemDelegate(ProjectItemDelegate())
        self.combo.currentIndexChanged.connect(self._on_selection_changed)
        layout.addWidget(self.combo, 1)

        # New project button
        self.new_btn = QPushButton("+ 新建项目")
        self.new_btn.setObjectName("primaryButton")
        self.new_btn.setMinimumHeight(40)
        self.new_btn.clicked.connect(self.new_project_requested.emit)
        layout.addWidget(self.new_btn)

    def set_projects(self, projects: list):
        """Set the list of available projects"""
        self._projects = projects

        # Block signals while updating
        self.combo.blockSignals(True)
        self.combo.clear()

        if not projects:
            self.combo.addItem("无项目 - 请创建新项目")
            self.combo.setEnabled(False)
        else:
            self.combo.setEnabled(True)

            for project in projects:
                # Use project name for display, store project in user role
                status_text = self._get_status_text(project.status)
                self.combo.addItem(f"{project.name} ({status_text})")
                self.combo.setItemData(self.combo.count() - 1, project, Qt.ItemDataRole.UserRole)

        self.combo.blockSignals(False)

        # Try to restore previous selection
        if self._current_project:
            self.select_project(self._current_project)

    def _get_status_text(self, status: ProjectStatus) -> str:
        """Get display text for status"""
        status_texts = {
            ProjectStatus.NEW: "新建",
            ProjectStatus.EXTRACTING: "提取中",
            ProjectStatus.OCR_RUNNING: "OCR中",
            ProjectStatus.INDEXING: "索引中",
            ProjectStatus.MATCHING: "匹配中",
            ProjectStatus.COMPLETED: "完成",
            ProjectStatus.ERROR: "出错",
        }
        return status_texts.get(status, "未知")

    def select_project(self, project: Project):
        """Select a specific project"""
        for i in range(self.combo.count()):
            item_project = self.combo.itemData(i, Qt.ItemDataRole.UserRole)
            if item_project and item_project.name == project.name:
                self.combo.setCurrentIndex(i)
                # Manually emit signal in case index didn't change
                self._current_project = project
                self.project_selected.emit(project)
                return

    def _on_selection_changed(self, index: int):
        """Handle selection change"""
        if index >= 0:
            project = self.combo.itemData(index, Qt.ItemDataRole.UserRole)
            self._current_project = project
            self.project_selected.emit(project)

    def current_project(self) -> Project:
        """Get the currently selected project"""
        return self._current_project

    def refresh(self):
        """Refresh the project list"""
        from models.project import ProjectManager

        manager = ProjectManager()
        projects = manager.list_projects()
        self.set_projects(projects)
        self._refresh_recent_projects()

    def _refresh_recent_projects(self):
        """Refresh the recent projects dropdown"""
        self.recent_combo.blockSignals(True)
        self.recent_combo.clear()

        recent_projects = self._recent_manager.get_recent_projects()

        if not recent_projects:
            self.recent_combo.addItem("最近项目 (无)")
            self.recent_combo.setEnabled(False)
        else:
            self.recent_combo.setEnabled(True)
            self.recent_combo.addItem(f"最近项目 ({len(recent_projects)})")
            self.recent_combo.setItemData(0, None, Qt.ItemDataRole.UserRole)

            for rp in recent_projects:
                # Format last accessed time
                try:
                    dt = datetime.fromisoformat(rp.last_accessed)
                    time_str = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    time_str = "未知时间"

                display_text = f"{rp.name} - {time_str}"
                self.recent_combo.addItem(display_text)
                self.recent_combo.setItemData(self.recent_combo.count() - 1, rp, Qt.ItemDataRole.UserRole)

        self.recent_combo.blockSignals(False)

    def _on_recent_selection_changed(self, index: int):
        """Handle recent project selection change"""
        if index <= 0:  # Skip header item
            return

        recent_project = self.recent_combo.itemData(index, Qt.ItemDataRole.UserRole)
        if recent_project and isinstance(recent_project, RecentProject):
            # Emit the path for the main window to handle
            self.recent_project_selected.emit(recent_project.path)

        # Reset to header after selection
        self.recent_combo.blockSignals(True)
        self.recent_combo.setCurrentIndex(0)
        self.recent_combo.blockSignals(False)

    def add_to_recent(self, project: Project):
        """Add a project to the recent projects list"""
        if project:
            self._recent_manager.add_project(project.name, project.project_dir)
            self._refresh_recent_projects()


class ProjectHeader(QFrame):
    """A header widget with project selector and app title"""

    project_selected = pyqtSignal(object)  # Project
    new_project_requested = pyqtSignal()
    settings_requested = pyqtSignal()
    recent_project_selected = pyqtSignal(str)  # path to recent project

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("header")
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 12, 24, 12)
        layout.setSpacing(24)

        # App logo/title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(8)

        logo = QLabel("引")
        logo.setStyleSheet("""
            background-color: #DC2626;
            color: white;
            font-size: 16px;
            font-weight: bold;
            padding: 6px 10px;
            border-radius: 6px;
        """)
        title_layout.addWidget(logo)

        title = QLabel("引典")
        title.setObjectName("headerTitle")
        title_layout.addWidget(title)

        layout.addLayout(title_layout)

        # Project selector
        self.project_selector = ProjectSelector()
        self.project_selector.project_selected.connect(self.project_selected.emit)
        self.project_selector.new_project_requested.connect(self.new_project_requested.emit)
        self.project_selector.recent_project_selected.connect(self.recent_project_selected.emit)
        layout.addWidget(self.project_selector, 1)

        # Settings button
        settings_btn = QPushButton("⚙")
        settings_btn.setObjectName("iconButton")
        settings_btn.setToolTip("设置")
        settings_btn.clicked.connect(self.settings_requested.emit)
        layout.addWidget(settings_btn)

        # Styling
        self.setStyleSheet("""
            ProjectHeader {
                background-color: white;
                border-bottom: 1px solid #DEE2E6;
            }
        """)
        self.setFixedHeight(72)

    def set_projects(self, projects: list):
        """Set projects in the selector"""
        self.project_selector.set_projects(projects)

    def select_project(self, project: Project):
        """Select a project"""
        self.project_selector.select_project(project)

    def refresh(self):
        """Refresh the project list"""
        self.project_selector.refresh()

    def add_to_recent(self, project: Project):
        """Add a project to the recent projects list"""
        self.project_selector.add_to_recent(project)
