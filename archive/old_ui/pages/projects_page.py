"""
Projects Page - 项目管理页面
显示所有项目的列表，支持创建、删除、打开项目
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QMessageBox,
    QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QColor

from models.project import Project, ProjectManager, ProjectStatus
from ui.styles import fonts
from ui.styles.theme_manager import ThemeManager
from core.logging_config import get_logger

logger = get_logger("projects_page")


class ProjectCard(QFrame):
    """项目卡片组件"""
    clicked = pyqtSignal(Project)
    delete_requested = pyqtSignal(Project)

    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.theme = ThemeManager()
        self._is_hovered = False
        self._init_ui()
        self._setup_animations()

    def _setup_animations(self):
        """Setup hover animations"""
        # Border color animation
        self.border_anim = QVariantAnimation(self)
        self.border_anim.setDuration(200)
        self.border_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.border_anim.valueChanged.connect(self._update_border_color)

        # Background color animation
        self.bg_anim = QVariantAnimation(self)
        self.bg_anim.setDuration(200)
        self.bg_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.bg_anim.valueChanged.connect(self._update_background_color)

    def _update_border_color(self, color: QColor):
        """Update border color during animation"""
        bg_color = QColor("#FAFAFA") if self._is_hovered else QColor("#FFFFFF")
        self.setStyleSheet(f"""
            QFrame#projectCard {{
                background-color: {bg_color.name()};
                border: 1px solid {color.name()};
                border-radius: 0px;
            }}
        """)

    def _update_background_color(self, color: QColor):
        """Update background color during animation"""
        border_color = QColor(self.theme.get_color('primary-red')) if self._is_hovered else QColor("#E5E5E5")
        self.setStyleSheet(f"""
            QFrame#projectCard {{
                background-color: {color.name()};
                border: 1px solid {border_color.name()};
                border-radius: 0px;
            }}
        """)

    def _init_ui(self):
        """初始化UI"""
        self.setObjectName("projectCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(120)

        # 设置无障碍属性
        self.setAccessibleName(f"项目: {self.project.name}")
        self.setAccessibleDescription(f"项目状态: {self._get_status_text()}，点击打开项目")

        # Card styling
        self.setStyleSheet(f"""
            QFrame#projectCard {{
                background-color: #FFFFFF;
                border: 1px solid #E5E5E5;
                border-radius: 0px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        # Project name
        name_label = QLabel(self.project.name)
        name_label.setFont(fonts.get_ui_font('body', 600))
        name_label.setStyleSheet("color: #000000;")
        layout.addWidget(name_label)

        # Status and stats
        status_text = self._get_status_text()
        status_label = QLabel(status_text)
        status_label.setFont(fonts.font_small())
        status_label.setStyleSheet(f"color: {self._get_status_color()};")
        layout.addWidget(status_label)

        # Metadata
        meta_text = f"创建于 {self._format_date(self.project.created_at)}"
        if self.project.total_matches > 0:
            meta_text += f" • {self.project.total_matches} 个匹配"
        meta_label = QLabel(meta_text)
        meta_label.setFont(fonts.font_small())
        meta_label.setStyleSheet("color: #999999;")
        layout.addWidget(meta_label)

        # Bottom actions
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(8)

        # Delete button
        delete_btn = QPushButton("删除")
        delete_btn.setFont(fonts.font_small())
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setFixedHeight(28)
        delete_btn.setAccessibleName(f"删除项目: {self.project.name}")
        delete_btn.setAccessibleDescription("删除此项目及其所有文件，此操作不可恢复")
        delete_btn.setToolTip("删除项目（不可恢复）")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #EF4444;
                border: 1px solid #EF4444;
                padding: 0 12px;
            }
            QPushButton:hover {
                background-color: #FEE2E2;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.project))
        actions_layout.addWidget(delete_btn)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

    def _get_status_text(self) -> str:
        """获取状态文本"""
        status_map = {
            ProjectStatus.NEW: "新建项目",
            ProjectStatus.EXTRACTING: "提取中...",
            ProjectStatus.OCR_RUNNING: "OCR识别中...",
            ProjectStatus.INDEXING: "索引构建中...",
            ProjectStatus.MATCHING: "匹配中...",
            ProjectStatus.COMPLETED: f"已完成 • {self.project.total_matches} 个匹配",
            ProjectStatus.ERROR: "处理出错",
        }
        return status_map.get(self.project.status, "未知状态")

    def _get_status_color(self) -> str:
        """获取状态颜色"""
        if self.project.status == ProjectStatus.COMPLETED:
            return "#22C55E"
        elif self.project.status == ProjectStatus.ERROR:
            return "#EF4444"
        elif self.project.status == ProjectStatus.NEW:
            return "#6B7280"
        else:
            return "#3B82F6"

    def _format_date(self, iso_date: str) -> str:
        """格式化日期"""
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(iso_date)
            return dt.strftime("%Y-%m-%d %H:%M")
        except:
            return iso_date[:16]

    def enterEvent(self, event):
        """Handle mouse enter with animations"""
        if not self._is_hovered:
            self._is_hovered = True

            # Animate border from gray to red
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor("#E5E5E5"))
            self.border_anim.setEndValue(QColor(self.theme.get_color('primary-red')))
            self.border_anim.start()

            # Animate background from white to light gray
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor("#FFFFFF"))
            self.bg_anim.setEndValue(QColor("#FAFAFA"))
            self.bg_anim.start()

        super().enterEvent(event)

    def leaveEvent(self, event):
        """Handle mouse leave with animations"""
        if self._is_hovered:
            self._is_hovered = False

            # Animate border from red back to gray
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor(self.theme.get_color('primary-red')))
            self.border_anim.setEndValue(QColor("#E5E5E5"))
            self.border_anim.start()

            # Animate background from light gray back to white
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor("#FAFAFA"))
            self.bg_anim.setEndValue(QColor("#FFFFFF"))
            self.bg_anim.start()

        super().leaveEvent(event)

    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.project)
        super().mousePressEvent(event)


class ProjectsPage(QWidget):
    """项目管理页面"""
    project_selected = pyqtSignal(Project)

    def __init__(self, project_manager: ProjectManager, parent=None):
        super().__init__(parent)
        self.project_manager = project_manager
        self.theme = ThemeManager()
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(48, 64, 48, 64)
        layout.setSpacing(32)

        # Header
        header_layout = QHBoxLayout()

        title_label = QLabel("项目管理")
        title_label.setFont(fonts.font_title())
        title_label.setStyleSheet("color: #000000;")
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        # Create new project button
        self.new_project_btn = QPushButton("+ 新建项目")
        self.new_project_btn.setFont(fonts.get_ui_font('body', 600))
        self.new_project_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_project_btn.setFixedHeight(40)
        self.new_project_btn.setAccessibleName("新建项目按钮")
        self.new_project_btn.setAccessibleDescription("创建一个新的匹配项目")
        self.new_project_btn.setToolTip("新建项目 (Ctrl+N)")
        self.new_project_btn.setShortcut("Ctrl+N")
        self.new_project_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.theme.get_color('primary-red')};
                color: #FAFAFA;
                border: none;
                padding: 0 24px;
            }}
            QPushButton:hover {{
                background-color: {self.theme.get_color('primary-red-hover')};
            }}
        """)
        self.new_project_btn.clicked.connect(self._on_new_project)
        header_layout.addWidget(self.new_project_btn)

        layout.addLayout(header_layout)

        # Projects list container with scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        # Projects container
        self.projects_container = QWidget()
        self.projects_layout = QVBoxLayout(self.projects_container)
        self.projects_layout.setSpacing(16)
        self.projects_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.projects_container)
        layout.addWidget(scroll, 1)

        # Load projects
        self.refresh_projects()

    def refresh_projects(self):
        """刷新项目列表"""
        # Clear existing cards
        while self.projects_layout.count():
            item = self.projects_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Load projects
        projects = self.project_manager.list_projects()

        if not projects:
            # Show empty state
            empty_label = QLabel("暂无项目\n点击右上角的「+ 新建项目」开始")
            empty_label.setFont(fonts.font_body())
            empty_label.setStyleSheet("color: #999999;")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.projects_layout.addWidget(empty_label)
        else:
            # Add project cards
            for project in projects:
                card = ProjectCard(project)
                card.clicked.connect(self._on_project_clicked)
                card.delete_requested.connect(self._on_delete_project)
                self.projects_layout.addWidget(card)

    def _on_new_project(self):
        """创建新项目"""
        name, ok = QInputDialog.getText(
            self,
            "新建项目",
            "请输入项目名称:",
            text=f"项目_{self._get_timestamp()}"
        )

        if ok and name:
            try:
                project = self.project_manager.create_project(name)
                logger.info(f"创建新项目: {name}")
                self.refresh_projects()
                QMessageBox.information(
                    self,
                    "成功",
                    f"项目「{name}」创建成功"
                )
            except Exception as e:
                logger.error(f"创建项目失败: {e}", exc_info=True)
                QMessageBox.critical(
                    self,
                    "错误",
                    f"创建项目失败:\n{str(e)}"
                )

    def _on_project_clicked(self, project: Project):
        """项目被点击"""
        self.project_selected.emit(project)

    def _on_delete_project(self, project: Project):
        """删除项目"""
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除项目「{project.name}」吗?\n\n"
            "此操作将删除项目下的所有文件，且无法恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                import shutil
                shutil.rmtree(project.project_dir)
                logger.info(f"已删除项目: {project.name}")
                self.refresh_projects()
                QMessageBox.information(
                    self,
                    "成功",
                    f"项目「{project.name}」已删除"
                )
            except Exception as e:
                logger.error(f"删除项目失败: {e}", exc_info=True)
                QMessageBox.critical(
                    self,
                    "错误",
                    f"删除项目失败:\n{str(e)}"
                )

    def _get_timestamp(self) -> str:
        """获取时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")
