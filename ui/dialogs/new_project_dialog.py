"""
新建项目对话框
允许用户创建新项目并指定项目名称
"""
from datetime import datetime
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt


class NewProjectDialog(QDialog):
    """新建项目对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.project_name = ""
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("新建项目")
        self.setFixedSize(480, 200)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(32, 32, 32, 32)

        # 标题
        title = QLabel("创建新项目")
        title.setStyleSheet("""
            font-size: 20px;
            font-weight: 600;
            color: #000000;
        """)
        layout.addWidget(title)

        # 说明文字
        desc = QLabel("为新项目输入一个名称，用于区分不同批次的文档处理任务。")
        desc.setStyleSheet("""
            font-size: 12px;
            color: #666666;
        """)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # 输入区域
        input_layout = QVBoxLayout()
        input_layout.setSpacing(8)

        label = QLabel("项目名称:")
        label.setStyleSheet("""
            font-size: 13px;
            color: #333333;
            font-weight: 500;
        """)
        input_layout.addWidget(label)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("例如: 2026年02月03日")
        # 设置默认值为当前日期
        default_name = datetime.now().strftime("%Y年%m月%d日")
        self.name_input.setText(default_name)
        self.name_input.selectAll()  # 选中默认文字，方便用户修改
        self.name_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 12px;
                font-size: 14px;
                border: 1px solid #E5E5E5;
                border-radius: 6px;
                background-color: #FFFFFF;
            }
            QLineEdit:focus {
                border: 1px solid #DC2626;
            }
        """)
        self.name_input.returnPressed.connect(self._on_confirm)
        input_layout.addWidget(self.name_input)

        layout.addLayout(input_layout)
        layout.addStretch()

        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()

        # 取消按钮
        cancel_btn = QPushButton("取消")
        cancel_btn.setFixedHeight(40)
        cancel_btn.setFixedWidth(100)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #000000;
                font-size: 14px;
                border: 1px solid #E5E5E5;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #F5F5F5;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        # 确认按钮
        confirm_btn = QPushButton("创建")
        confirm_btn.setFixedHeight(40)
        confirm_btn.setFixedWidth(100)
        confirm_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC2626;
                color: #FFFFFF;
                font-size: 14px;
                font-weight: 600;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #B91C1C;
            }
            QPushButton:pressed {
                background-color: #991B1B;
            }
        """)
        confirm_btn.clicked.connect(self._on_confirm)
        btn_layout.addWidget(confirm_btn)

        layout.addLayout(btn_layout)

        # 焦点到输入框
        self.name_input.setFocus()

    def _on_confirm(self):
        """确认创建"""
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(
                self,
                "输入错误",
                "项目名称不能为空，请输入一个有效的名称。"
            )
            self.name_input.setFocus()
            return

        # 验证项目名称（不能包含特殊字符）
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        if any(char in name for char in invalid_chars):
            QMessageBox.warning(
                self,
                "输入错误",
                f"项目名称不能包含以下字符: {' '.join(invalid_chars)}"
            )
            self.name_input.setFocus()
            return

        self.project_name = name
        self.accept()

    def get_project_name(self) -> str:
        """获取项目名称"""
        return self.project_name
