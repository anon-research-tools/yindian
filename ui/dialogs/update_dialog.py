"""
更新对话框
显示新版本信息并提供下载链接
"""
import webbrowser
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QFrame, QProgressBar
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont

from core.update_checker import UpdateInfo, check_for_updates_async, get_github_releases_url
from core.version import __version__


class UpdateNotificationBar(QFrame):
    """
    更新通知栏
    显示在窗口顶部的非侵入式通知
    """

    clicked = pyqtSignal()
    dismissed = pyqtSignal()

    def __init__(self, update_info: UpdateInfo, parent=None):
        super().__init__(parent)
        self.update_info = update_info
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        self.setObjectName("updateNotificationBar")
        self.setStyleSheet("""
            QFrame#updateNotificationBar {
                background-color: #e8f5e9;
                border: 1px solid #81c784;
                border-radius: 6px;
                padding: 8px;
            }
            QFrame#updateNotificationBar:hover {
                background-color: #c8e6c9;
            }
            QLabel {
                color: #2e7d32;
            }
            QPushButton {
                background-color: #4caf50;
                color: white;
                border: none;
                padding: 4px 12px;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #43a047;
            }
            QPushButton#dismissBtn {
                background-color: transparent;
                color: #666;
                padding: 4px 8px;
            }
            QPushButton#dismissBtn:hover {
                background-color: rgba(0, 0, 0, 0.1);
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        # Icon
        icon_label = QLabel("*")
        icon_label.setStyleSheet("font-size: 16px; color: #4caf50;")
        layout.addWidget(icon_label)

        # Message
        message = QLabel(
            f"<b>发现新版本</b>: v{self.update_info.latest_version} "
            f"(当前: v{self.update_info.current_version})"
        )
        message.setStyleSheet("font-size: 13px;")
        layout.addWidget(message, 1)

        # View button
        view_btn = QPushButton("查看更新")
        view_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        view_btn.clicked.connect(self._on_view_clicked)
        layout.addWidget(view_btn)

        # Dismiss button
        dismiss_btn = QPushButton("x")
        dismiss_btn.setObjectName("dismissBtn")
        dismiss_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        dismiss_btn.setFixedWidth(24)
        dismiss_btn.clicked.connect(self._on_dismiss_clicked)
        layout.addWidget(dismiss_btn)

    def _on_view_clicked(self):
        """查看更新按钮点击"""
        self.clicked.emit()

    def _on_dismiss_clicked(self):
        """关闭按钮点击"""
        self.dismissed.emit()
        self.hide()


class UpdateDialog(QDialog):
    """
    更新对话框
    显示详细的版本信息和更新日志
    """

    def __init__(self, update_info: UpdateInfo = None, parent=None):
        super().__init__(parent)
        self.update_info = update_info
        self._checking = update_info is None
        self._init_ui()

        if self._checking:
            self._check_updates()

    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle("检查更新")
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        # Header
        header_layout = QHBoxLayout()

        title_label = QLabel("引典 更新检查")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Version info frame
        self.version_frame = QFrame()
        self.version_frame.setStyleSheet("""
            QFrame {
                background-color: #f5f5f5;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 16px;
            }
        """)
        version_layout = QVBoxLayout(self.version_frame)

        self.current_version_label = QLabel(f"当前版本: v{__version__}")
        self.current_version_label.setStyleSheet("font-size: 14px; color: #666;")
        version_layout.addWidget(self.current_version_label)

        self.latest_version_label = QLabel("最新版本: 检查中...")
        self.latest_version_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        version_layout.addWidget(self.latest_version_label)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-size: 13px; margin-top: 8px;")
        version_layout.addWidget(self.status_label)

        layout.addWidget(self.version_frame)

        # Progress bar (shown during check)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #e0e0e0;
                border: none;
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background-color: #4caf50;
                border-radius: 2px;
            }
        """)
        layout.addWidget(self.progress_bar)

        # Release notes
        notes_label = QLabel("更新说明:")
        notes_label.setStyleSheet("font-size: 13px; font-weight: bold; margin-top: 8px;")
        layout.addWidget(notes_label)

        self.notes_text = QTextEdit()
        self.notes_text.setReadOnly(True)
        self.notes_text.setStyleSheet("""
            QTextEdit {
                background-color: #fafafa;
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
        """)
        self.notes_text.setPlaceholderText("暂无更新说明")
        layout.addWidget(self.notes_text, 1)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.refresh_btn = QPushButton("重新检查")
        self.refresh_btn.clicked.connect(self._check_updates)
        btn_layout.addWidget(self.refresh_btn)

        self.download_btn = QPushButton("下载更新")
        self.download_btn.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #43a047;
            }
            QPushButton:disabled {
                background-color: #bdbdbd;
            }
        """)
        self.download_btn.clicked.connect(self._on_download)
        self.download_btn.setEnabled(False)
        btn_layout.addWidget(self.download_btn)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

        # Initial update if we have info
        if self.update_info:
            self._update_ui_with_info(self.update_info)
            self.progress_bar.hide()

    def _check_updates(self):
        """检查更新"""
        self._checking = True
        self.progress_bar.show()
        self.refresh_btn.setEnabled(False)
        self.download_btn.setEnabled(False)
        self.latest_version_label.setText("最新版本: 检查中...")
        self.status_label.setText("")
        self.notes_text.clear()

        check_for_updates_async(self._on_update_checked)

    def _on_update_checked(self, info: UpdateInfo):
        """更新检查完成回调"""
        self._checking = False
        self.progress_bar.hide()
        self.refresh_btn.setEnabled(True)

        if info:
            self.update_info = info
            self._update_ui_with_info(info)
        else:
            self.latest_version_label.setText("最新版本: 无法获取")
            self.status_label.setText("无法连接到更新服务器，请检查网络连接")
            self.status_label.setStyleSheet("font-size: 13px; margin-top: 8px; color: #e74c3c;")

    def _update_ui_with_info(self, info: UpdateInfo):
        """使用更新信息更新界面"""
        self.latest_version_label.setText(f"最新版本: v{info.latest_version}")

        if info.available:
            self.status_label.setText("发现新版本！建议更新到最新版本以获得最佳体验。")
            self.status_label.setStyleSheet("font-size: 13px; margin-top: 8px; color: #4caf50;")
            self.download_btn.setEnabled(True)

            # Parse and display release notes
            if info.release_notes:
                self.notes_text.setMarkdown(info.release_notes)
            else:
                self.notes_text.setPlainText("暂无更新说明")

            # Add published date if available
            if info.published_at:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(info.published_at.replace('Z', '+00:00'))
                    date_str = dt.strftime('%Y-%m-%d %H:%M')
                    current_text = self.notes_text.toPlainText()
                    self.notes_text.setPlainText(f"发布时间: {date_str}\n\n{current_text}")
                except Exception:
                    pass
        else:
            self.status_label.setText("当前已是最新版本！")
            self.status_label.setStyleSheet("font-size: 13px; margin-top: 8px; color: #2196f3;")
            self.download_btn.setEnabled(False)
            self.notes_text.setPlainText("您正在使用最新版本的引典软件。")

    def _on_download(self):
        """下载按钮点击"""
        if self.update_info and self.update_info.release_url:
            webbrowser.open(self.update_info.release_url)
        else:
            webbrowser.open(get_github_releases_url())


class UpdateChecker:
    """
    更新检查器
    用于在应用启动时自动检查更新
    """

    def __init__(self, parent_window):
        """
        初始化更新检查器

        Args:
            parent_window: 父窗口，用于显示通知和对话框
        """
        self.parent = parent_window
        self.update_info = None
        self.notification_bar = None

    def check_on_startup(self, delay_ms: int = 3000):
        """
        延迟启动更新检查

        Args:
            delay_ms: 延迟时间（毫秒）
        """
        QTimer.singleShot(delay_ms, self._do_check)

    def _do_check(self):
        """执行更新检查"""
        check_for_updates_async(self._on_update_available)

    def _on_update_available(self, info: UpdateInfo):
        """更新检查完成回调"""
        if info and info.available:
            self.update_info = info
            self._show_notification()

    def _show_notification(self):
        """显示更新通知栏"""
        if not self.update_info:
            return

        # Create notification bar
        self.notification_bar = UpdateNotificationBar(self.update_info, self.parent)
        self.notification_bar.clicked.connect(self._show_update_dialog)
        self.notification_bar.dismissed.connect(self._on_notification_dismissed)

        # Insert at the top of the main layout
        if hasattr(self.parent, 'centralWidget'):
            central = self.parent.centralWidget()
            if central and central.layout():
                central.layout().insertWidget(0, self.notification_bar)

    def _show_update_dialog(self):
        """显示更新对话框"""
        dialog = UpdateDialog(self.update_info, self.parent)
        dialog.exec()

    def _on_notification_dismissed(self):
        """通知被关闭"""
        if self.notification_bar:
            self.notification_bar.deleteLater()
            self.notification_bar = None

    def show_check_dialog(self):
        """
        显示更新检查对话框（手动触发）
        """
        dialog = UpdateDialog(parent=self.parent)
        dialog.exec()
