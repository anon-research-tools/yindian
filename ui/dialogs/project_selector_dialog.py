"""
项目选择对话框
用于导入之前的项目
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QMessageBox
)
from PyQt6.QtCore import Qt
from models.project import ProjectManager, Project
from core.logging_config import get_logger

logger = get_logger("project_selector")


class ProjectSelectorDialog(QDialog):
    """项目选择对话框"""

    def __init__(self, project_manager: ProjectManager, parent=None):
        super().__init__(parent)
        self.project_manager = project_manager
        self.selected_project: Project = None
        self._init_ui()
        self._load_projects()

    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle("导入项目")
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # 标题
        title_label = QLabel("选择要导入的历史项目")
        title_label.setStyleSheet("""
            font-size: 16px;
            font-weight: 600;
            color: #000000;
        """)
        layout.addWidget(title_label)

        # 说明
        hint_label = QLabel("导入后将继续使用该项目的文件和处理结果")
        hint_label.setStyleSheet("color: #666666; font-size: 12px;")
        layout.addWidget(hint_label)

        # 项目列表
        self.project_list = QListWidget()
        self.project_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #E5E5E5;
                border-radius: 8px;
                background-color: #FFFFFF;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #F0F0F0;
            }
            QListWidget::item:selected {
                background-color: #FEF2F2;
                color: #DC2626;
            }
            QListWidget::item:hover {
                background-color: #FAFAFA;
            }
        """)
        self.project_list.itemDoubleClicked.connect(self._on_double_click)
        layout.addWidget(self.project_list)

        # 空状态提示
        self.empty_label = QLabel("没有找到历史项目")
        self.empty_label.setStyleSheet("""
            color: #999999;
            font-size: 14px;
            padding: 40px;
        """)
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.hide()
        layout.addWidget(self.empty_label)

        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px solid #E5E5E5;
                border-radius: 6px;
                padding: 8px 20px;
                font-size: 13px;
                color: #000000;
            }
            QPushButton:hover {
                background-color: #F5F5F5;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        self.import_btn = QPushButton("导入选中项目")
        self.import_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC2626;
                color: #FAFAFA;
                font-size: 13px;
                font-weight: 600;
                border: none;
                border-radius: 6px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #B91C1C;
            }
            QPushButton:disabled {
                background-color: #CCCCCC;
            }
        """)
        self.import_btn.clicked.connect(self._on_import)
        self.import_btn.setEnabled(False)
        btn_layout.addWidget(self.import_btn)

        layout.addLayout(btn_layout)

        # 连接选择变化信号
        self.project_list.itemSelectionChanged.connect(self._on_selection_changed)

    def _load_projects(self):
        """加载项目列表"""
        try:
            projects = self.project_manager.list_projects()

            if not projects:
                self.project_list.hide()
                self.empty_label.show()
                return

            self.empty_label.hide()
            self.project_list.show()

            for project in projects:
                item = QListWidgetItem()

                # 格式化显示文本
                status_text = {
                    "new": "新建",
                    "extracting": "提取中",
                    "ocr_running": "OCR中",
                    "indexing": "索引中",
                    "matching": "匹配中",
                    "completed": "已完成",
                    "error": "错误"
                }.get(project.status.value, project.status.value)

                # 格式化时间
                try:
                    from datetime import datetime
                    created = datetime.fromisoformat(project.created_at)
                    time_str = created.strftime("%Y-%m-%d %H:%M")
                except Exception:
                    time_str = project.created_at[:16] if project.created_at else "未知时间"

                display_text = f"{project.name}\n状态: {status_text}  |  创建时间: {time_str}"
                if project.total_matches > 0:
                    display_text += f"  |  匹配数: {project.total_matches}"

                item.setText(display_text)
                item.setData(Qt.ItemDataRole.UserRole, project)

                self.project_list.addItem(item)

        except Exception as e:
            logger.error(f"加载项目列表失败: {e}", exc_info=True)
            QMessageBox.warning(self, "加载失败", f"无法加载项目列表:\n{str(e)}")

    def _on_selection_changed(self):
        """选择变化时更新按钮状态"""
        has_selection = len(self.project_list.selectedItems()) > 0
        self.import_btn.setEnabled(has_selection)

    def _on_double_click(self, item: QListWidgetItem):
        """双击项目直接导入"""
        self._on_import()

    def _on_import(self):
        """导入选中的项目"""
        selected_items = self.project_list.selectedItems()
        if not selected_items:
            return

        self.selected_project = selected_items[0].data(Qt.ItemDataRole.UserRole)
        self.accept()

    def get_selected_project(self) -> Project:
        """获取选中的项目"""
        return self.selected_project
