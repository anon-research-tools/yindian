"""
主窗口 - Japanese-Swiss 风格版本
根据 Pencil 设计实现的新界面
"""
import os
import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QApplication
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

from models.project import Project, ProjectManager
from models.document import DocumentType
from core.logging_config import get_logger
from ui.components.navigation_rail import NavigationRail
from ui.components.upload_card import UploadCard
from ui.components.banner_message import BannerMessage
from ui.pages.history_page import HistoryPage
from ui.styles.theme_manager import ThemeManager
from ui.styles import fonts
from ui.components.toast_notification import ToastManager
from ui.strings import get_string as _

logger = get_logger("main_window_v2")


class ProcessingThread(QThread):
    """处理线程 - 与 simple 版本相同"""
    progress_updated = pyqtSignal(str, int, int, str)
    finished = pyqtSignal(bool, str, int)

    def __init__(self, project: Project, ocr_engine: str = "paddle",
                 gemini_api_key: str = "", ocr_workers: int = None):
        super().__init__()
        self.project = project
        self.ocr_engine = ocr_engine
        self.gemini_api_key = gemini_api_key
        self.ocr_workers = ocr_workers
        self.pipeline = None
        self._cancelled = False
        self._match_count = 0

    def run(self):
        try:
            from core.pipeline import ProcessingPipeline

            self.pipeline = ProcessingPipeline(
                self.project,
                ocr_engine=self.ocr_engine,
                gemini_api_key=self.gemini_api_key,
                ocr_workers=self.ocr_workers
            )

            self.pipeline.set_progress_callback(
                lambda stage, current, total, msg:
                self.progress_updated.emit(stage, current, total, msg)
            )

            def match_callback(match_dict):
                self._match_count += 1
            self.pipeline.set_match_callback(match_callback)

            success = self.pipeline.run_full_pipeline()

            if self._cancelled:
                self.finished.emit(False, "处理已取消", 0)
            elif success:
                self.finished.emit(True, "处理完成", self._match_count)
            else:
                self.finished.emit(False, "处理失败，请检查文件是否有效", 0)

        except Exception as e:
            error_msg = f"处理出错: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.finished.emit(False, error_msg, 0)

    def cancel(self):
        self._cancelled = True
        if self.pipeline:
            try:
                self.pipeline.cancel()
            except Exception:
                pass


class MainWindow(QMainWindow):
    """
    主窗口 - Japanese-Swiss 风格

    窗口尺寸: 1440×900
    布局: 左侧导航栏 (64px) + 右侧内容区
    """

    def __init__(self):
        super().__init__()
        self.project_manager = ProjectManager()
        self.current_project: Project = None
        self._thread = None
        self._is_processing = False

        # 主题管理器
        self.theme_manager = ThemeManager()

        # 初始化
        self._init_fonts()
        self._init_ui()
        self._init_project()
        self._init_shortcuts()
        self._init_toast()

    def _init_fonts(self):
        """初始化字体"""
        fonts.setup_application_fonts()

    def _init_shortcuts(self):
        """初始化全局键盘快捷键"""
        from PyQt6.QtGui import QShortcut, QKeySequence

        # Ctrl+, 打开设置
        settings_shortcut = QShortcut(QKeySequence("Ctrl+,"), self)
        settings_shortcut.activated.connect(self._show_settings)

        # Ctrl+H 查看历史（切换到历史页面）
        history_shortcut = QShortcut(QKeySequence("Ctrl+H"), self)
        history_shortcut.activated.connect(lambda: self._on_page_changed('history'))

        # Ctrl+O 打开文件选择（source card）
        open_source_shortcut = QShortcut(QKeySequence("Ctrl+O"), self)
        open_source_shortcut.activated.connect(self.source_card._open_file_dialog)

        # Ctrl+N 新建项目
        new_project_shortcut = QShortcut(QKeySequence("Ctrl+N"), self)
        new_project_shortcut.activated.connect(self._create_new_project)

    def _init_toast(self):
        """初始化 Toast 通知管理器"""
        self.toast = ToastManager(self)

    def _create_new_project(self):
        """创建新项目"""
        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(project_name)
            
            # 清空上传的文件
            self.source_card.clear_files()
            self.target_card.clear_files()
            
            self.toast.success(f"已创建新项目: {project_name}")
            logger.info(f"已创建新项目: {project_name}")
        except Exception as e:
            self.toast.error(f"创建项目失败: {str(e)}")
            logger.error(f"创建项目失败: {e}")

    def _init_ui(self):
        """初始化界面"""
        from ui.styles.responsive import get_responsive_manager

        self.setWindowTitle(_('app_full_name'))

        # 响应式窗口尺寸
        self._responsive = get_responsive_manager()
        min_w, min_h = self._responsive.get_minimum_window_size()
        default_w, default_h = self._responsive.get_default_window_size()

        self.setMinimumSize(min_w, min_h)  # 最小 1024×768
        self.resize(default_w, default_h)   # 默认 1440×900

        # 窗口居中显示（基于可用区域，排除 Dock 和菜单栏）
        from PyQt6.QtGui import QScreen
        screen = QApplication.primaryScreen()
        if screen:
            avail = screen.availableGeometry()
            x = avail.x() + (avail.width() - default_w) // 2
            y = avail.y() + (avail.height() - default_h) // 2
            self.move(x, y)

        # 中央容器
        central = QWidget()
        central.setStyleSheet("background-color: #F2F2F7;")
        self.setCentralWidget(central)

        # 主布局 - 水平方向 (Navigation Rail + Content Area)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ===== 左侧导航栏 =====
        self.nav_rail = NavigationRail()
        self.nav_rail.page_changed.connect(self._on_page_changed)
        main_layout.addWidget(self.nav_rail)

        # ===== 右侧内容区域 =====
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background: transparent;")

        # 创建各个页面
        self.home_page = self._create_home_page()
        self.history_page = HistoryPage(self.project_manager, self)

        self.content_stack.addWidget(self.home_page)        # index 0
        self.content_stack.addWidget(self.history_page)     # index 1

        # Connect page signals
        self.history_page.report_requested.connect(self._on_report_requested)
        self.history_page.project_selected.connect(self._on_project_selected)

        main_layout.addWidget(self.content_stack, 1)

    def _create_home_page(self) -> QWidget:
        """创建主页 - 文件上传和处理"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ===== 顶部标题区域 =====
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(64, 48, 64, 0)
        header_layout.setSpacing(8)

        # 页面标题
        title_label = QLabel("引典 · 引文智能匹配")
        title_label.setObjectName("headerTitle")
        title_label.setStyleSheet("""
            font-family: 'PingFang SC', 'SF Pro Display', sans-serif;
            font-size: 32px; font-weight: 600;
            color: #1D1D1F;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title_label)

        # 副标题 (Pencil: Inter 15px, $--gray-secondary)
        subtitle_text = _('main_subtitle')
        subtitle_label = QLabel(subtitle_text)
        subtitle_label.setStyleSheet("""
            font-family: 'Inter Variable', 'Inter', sans-serif;
            font-size: 15px;
            color: #86868B;
        """)
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if not subtitle_text:
            subtitle_label.hide()
        header_layout.addWidget(subtitle_label)

        layout.addWidget(header_widget)

        # ===== 中部内容区域 =====
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(64, 0, 64, 0)
        content_layout.setSpacing(36)

        # 上方弹性间距 — 将卡片区域推向垂直居中
        content_layout.addStretch(1)

        # === 上传卡片容器 (Pencil: gap 32px) ===
        cards_widget = QWidget()
        cards_layout = QHBoxLayout(cards_widget)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(32)
        
        # 設置卡片最小寬度，避免過窄
        min_card_width = 360

        # Source card
        self.source_card = UploadCard(
            card_type="source",
            title_en=_('source_card_title_en'),
            title_cn=_('source_card_title_cn'),
            subtitle=_('source_card_subtitle'),
            accent_color="#DC2626",
            footer_text=_('source_card_footer')
        )
        self.source_card.setMinimumWidth(min_card_width)
        self.source_card.files_added.connect(self._on_source_files)
        cards_layout.addWidget(self.source_card)

        # Target card
        self.target_card = UploadCard(
            card_type="target",
            title_en=_('target_card_title_en'),
            title_cn=_('target_card_title_cn'),
            subtitle=_('target_card_subtitle'),
            accent_color="#3B82F6",
            footer_text=_('target_card_footer')
        )
        self.target_card.setMinimumWidth(min_card_width)
        self.target_card.files_added.connect(self._on_target_files)
        cards_layout.addWidget(self.target_card)

        content_layout.addWidget(cards_widget)

        # === 操作区域 (Pencil: vertical, gap 16, center aligned) ===
        action_area = QVBoxLayout()
        action_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_area.setSpacing(16)

        button_container = QHBoxLayout()
        button_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_container.setSpacing(16)

        # 主操作按钮 (Pencil: width 260, height 48, Space Grotesk 15px 500)
        self.start_btn = QPushButton(_('btn_start_matching'))
        self.start_btn.setObjectName("primaryButton")
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setFixedSize(260, 48)
        self.start_btn.setAccessibleName(_('btn_start_matching'))
        self.start_btn.setAccessibleDescription("开始执行文档匹配处理")
        self.start_btn.setToolTip(_('btn_start_matching'))
        self.start_btn.setShortcut("Ctrl+Return")
        self.start_btn.setStyleSheet("""
            QPushButton#primaryButton {
                background-color: #DC2626;
                color: #FFFFFF;
                font-family: 'PingFang SC', 'Inter Variable', sans-serif;
                font-size: 15px;
                font-weight: 500;
                border: none;
                border-radius: 8px;
            }
            QPushButton#primaryButton:hover {
                background-color: #B91C1C;
            }
            QPushButton#primaryButton:pressed {
                background-color: #991B1B;
            }
            QPushButton#primaryButton:disabled {
                background-color: #AEAEB2;
            }
        """)
        self.start_btn.clicked.connect(self._on_start)
        button_container.addWidget(self.start_btn)

        # 停止按钮（初始隐藏）
        self.stop_btn = QPushButton(_('btn_stop_processing'))
        self.stop_btn.setObjectName("secondaryButton")
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.setFixedHeight(48)
        self.stop_btn.setFont(fonts.font_label())
        self.stop_btn.setAccessibleName(_('btn_stop_processing'))
        self.stop_btn.setAccessibleDescription("停止当前正在进行的处理任务")
        self.stop_btn.setToolTip(_('btn_stop_processing'))
        self.stop_btn.setShortcut("Esc")
        self.stop_btn.setStyleSheet("""
            QPushButton#secondaryButton {
                background-color: rgba(0, 0, 0, 0.03);
                color: #86868B;
                font-family: 'PingFang SC', 'Inter Variable', sans-serif;
                font-size: 14px;
                font-weight: 600;
                letter-spacing: 0.04em;
                border: 1px solid rgba(0, 0, 0, 0.06);
                border-radius: 8px;
                padding: 0 56px;
                min-height: 44px;
            }
            QPushButton#secondaryButton:hover {
                background-color: rgba(0, 0, 0, 0.05);
                border-color: rgba(0, 0, 0, 0.1);
            }
            QPushButton#secondaryButton:pressed {
                background-color: rgba(0, 0, 0, 0.08);
            }
        """)
        self.stop_btn.clicked.connect(self._on_stop)
        self.stop_btn.hide()
        button_container.addWidget(self.stop_btn)

        action_area.addLayout(button_container)

        # 状态提示 (Pencil: Inter 12px, $--gray-muted)
        self.status_label = QLabel(_('status_ready'))
        self.status_label.setStyleSheet(f"""
            font-family: 'Inter Variable', 'Inter', sans-serif;
            font-size: 12px;
            color: {self.theme_manager.get_color('text-muted')};
        """)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_area.addWidget(self.status_label)

        content_layout.addLayout(action_area)

        # === Progress area (initially hidden) ===
        self.progress_area = QFrame()
        self.progress_area.setObjectName("progressArea")
        self.progress_area.setStyleSheet("""
            QFrame#progressArea {
                background-color: rgba(255, 255, 255, 0.72);
                border: 1px solid rgba(0, 0, 0, 0.06);
                border-radius: 12px;
            }
        """)
        self.progress_area.hide()

        from PyQt6.QtWidgets import QProgressBar
        progress_inner = QVBoxLayout(self.progress_area)
        progress_inner.setContentsMargins(24, 20, 24, 20)
        progress_inner.setSpacing(16)

        # Step indicators: Extract → OCR → Index → Match
        steps_widget = QWidget()
        steps_layout = QHBoxLayout(steps_widget)
        steps_layout.setContentsMargins(0, 0, 0, 0)
        steps_layout.setSpacing(0)

        self._step_labels = []
        self._step_dots = []
        step_names = ["提取PDF", "OCR识别", "构建索引", "文本匹配"]
        step_keys = ["extract", "ocr", "index", "match"]
        self._step_keys = step_keys

        for i, name in enumerate(step_names):
            if i > 0:
                line = QFrame()
                line.setFixedHeight(2)
                line.setStyleSheet("background-color: rgba(0, 0, 0, 0.06); border: none;")
                steps_layout.addWidget(line, 1)

            step_container = QWidget()
            step_container.setFixedWidth(80)
            step_v = QVBoxLayout(step_container)
            step_v.setContentsMargins(0, 0, 0, 0)
            step_v.setSpacing(6)
            step_v.setAlignment(Qt.AlignmentFlag.AlignCenter)

            dot = QLabel("\u25cf")
            dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
            dot.setStyleSheet("font-size: 12px; color: rgba(0, 0, 0, 0.15);")
            self._step_dots.append(dot)
            step_v.addWidget(dot)

            label = QLabel(name)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("font-size: 11px; color: #86868B;")
            self._step_labels.append(label)
            step_v.addWidget(label)

            steps_layout.addWidget(step_container)

        progress_inner.addWidget(steps_widget)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: rgba(0, 0, 0, 0.06);
                border: none;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background-color: #DC2626;
                border-radius: 3px;
            }
        """)
        self.progress_bar.setValue(0)
        progress_inner.addWidget(self.progress_bar)

        self.progress_status_label = QLabel("")
        self.progress_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.progress_status_label.setStyleSheet("font-size: 12px; color: #86868B;")
        progress_inner.addWidget(self.progress_status_label)

        content_layout.addWidget(self.progress_area)

        # 下方弹性间距 — 与上方 stretch 配合实现垂直居中
        content_layout.addStretch(1)

        layout.addWidget(content_widget, 1)

        # ===== 底部版权区域 (Pencil: padding [8,0], Inter 11px) =====
        footer_widget = QWidget()
        footer_layout = QVBoxLayout(footer_widget)
        footer_layout.setContentsMargins(64, 8, 64, 8)

        copyright_label = QLabel(_('copyright'))
        copyright_label.setStyleSheet(f"""
            font-family: 'Inter Variable', 'Inter', sans-serif;
            font-size: 11px;
            color: {self.theme_manager.get_color('text-muted')};
        """)
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_layout.addWidget(copyright_label)
        
        layout.addWidget(footer_widget)

        # 设置Tab顺序 - 在所有控件创建后
        self.setTabOrder(self.source_card.drop_zone, self.target_card.drop_zone)
        self.setTabOrder(self.target_card.drop_zone, self.start_btn)
        self.setTabOrder(self.start_btn, self.stop_btn)

        return page

    def _on_page_changed(self, page: str):
        """处理页面切换"""
        page_index = {
            'home': 0,
            'history': 1,
            'settings': 0,  # Settings 打开对话框，保持在 home
            'help': 0,  # Help 打开帮助文档，保持在 home
        }

        if page == 'settings':
            # 打开设置对话框
            self._show_settings()
        elif page == 'help':
            # 打开帮助文档
            self._open_help_documentation()
        else:
            # 切换页面
            idx = page_index.get(page, 0)
            self.content_stack.setCurrentIndex(idx)

            # Refresh page data when navigating to it
            if page == 'history':
                self.history_page.refresh_history()

    def _show_settings(self):
        """显示设置对话框"""
        try:
            from ui.dialogs.settings_dialog import SettingsDialog
            dialog = SettingsDialog(self)
            dialog.exec()
        except Exception as e:
            logger.error(f"无法打开设置: {e}", exc_info=True)

    def _open_help_documentation(self):
        """打开帮助文档"""
        import os
        import subprocess

        # 获取帮助文档路径
        current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        help_path = os.path.join(current_dir, "docs", "help.html")

        if os.path.exists(help_path):
            try:
                # macOS: 使用 open 命令
                subprocess.run(['open', help_path])
                logger.info(f"打开帮助文档: {help_path}")
                self.toast.success("已打开帮助文档")
            except Exception as e:
                logger.error(f"无法打开帮助文档: {e}", exc_info=True)
                self.toast.error(f"无法打开帮助文档: {str(e)}")
        else:
            self.toast.warning(f"帮助文档不存在: {help_path}")

    def _on_project_selected(self, project: Project):
        """处理项目选择"""
        from PyQt6.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self,
            "切换项目",
            f"是否切换到项目「{project.name}」？\n\n"
            "当前未保存的工作将会丢失。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.current_project = project
            logger.info(f"切换到项目: {project.name}")

            # Switch to home page
            self.nav_rail.set_active('home')
            self.content_stack.setCurrentIndex(0)

            # Clear current files in upload cards
            self.source_card.clear_files()
            self.target_card.clear_files()

            # Update status
            self.status_label.setText(f"已切换到项目: {project.name}")
            self.status_label.setStyleSheet("font-size: 11px; color: #3B82F6;")

    def _on_report_requested(self, project: Project):
        """打开项目报告"""
        import os
        from PyQt6.QtWidgets import QMessageBox

        # Check if output directory exists
        output_dir = project.output_dir
        if not os.path.exists(output_dir):
            self.toast.warning(
                f"项目「{project.name}」的报告不存在。请确保项目已成功完成处理。"
            )
            return

        # Look for HTML report
        report_files = [f for f in os.listdir(output_dir) if f.endswith('.html')]
        if not report_files:
            self.toast.warning(f"未找到项目「{project.name}」的HTML报告。")
            return

        # Open the first HTML report
        report_path = os.path.join(output_dir, report_files[0])
        try:
            import webbrowser
            webbrowser.open(f"file://{report_path}")
            logger.info(f"打开报告: {report_path}")
        except Exception as e:
            logger.error(f"打开报告失败: {e}", exc_info=True)
            self.toast.error(f"无法打开报告: {str(e)}")

    def _init_project(self):
        """初始化项目 - 创建带时间戳的新项目"""
        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(project_name)
            logger.info(f"已创建新项目: {project_name}")
        except Exception as e:
            logger.warning(f"初始化项目失败: {e}")

    def _on_source_files(self, files: list):
        """处理原书文件添加"""
        self._add_files_to_project(files, DocumentType.SOURCE)

    def _on_target_files(self, files: list):
        """处理古籍库文件添加"""
        self._add_files_to_project(files, DocumentType.TARGET)

    def _add_files_to_project(self, files: list, doc_type: DocumentType):
        """将文件添加到项目"""
        if not self.current_project:
            self.toast.error("项目未初始化，请重启软件")
            return

        try:
            from core.pipeline import ProcessingPipeline
            pipeline = ProcessingPipeline(self.current_project)

            success_count = 0
            errors = []

            for path in files:
                try:
                    pipeline.add_document(path, doc_type)
                    success_count += 1
                except Exception as e:
                    errors.append(f"{os.path.basename(path)}: {str(e)}")

            # 更新状态
            type_name = "原书" if doc_type == DocumentType.SOURCE else "古籍库"
            if success_count > 0:
                self.status_label.setText(f"已添加 {success_count} 个{type_name}文件")
                self.status_label.setStyleSheet("font-size: 11px; color: #22C55E;")

            # 显示错误（如果有）
            if errors:
                error_msg = "\n".join(errors[:3])
                if len(errors) > 3:
                    error_msg += f"\n...等 {len(errors)} 个文件添加失败"
                self.toast.warning(f"部分文件添加失败:\n{error_msg}")

        except Exception as e:
            self.toast.error(f"添加文件失败: {str(e)}")

    def _on_start(self):
        """开始处理"""
        # 验证文件
        source_files = self.source_card.get_files()
        target_files = self.target_card.get_files()

        if not source_files:
            self.toast.warning("请先添加原书 PDF 文件")
            return
        if not target_files:
            self.toast.warning("请先添加古籍库 PDF 文件")
            return

        if self._is_processing:
            return

        # 确认开始
        from PyQt6.QtWidgets import QMessageBox
        total_files = len(source_files) + len(target_files)
        reply = QMessageBox.question(
            self, "确认开始",
            f"即将处理 {total_files} 个文件\n\n"
            f"原书: {len(source_files)} 个\n"
            f"古籍库: {len(target_files)} 个\n\n"
            "处理过程可能需要较长时间，是否继续？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        # 加载设置
        try:
            from ui.dialogs.settings_dialog import load_settings
            settings = load_settings()
        except Exception:
            settings = {"ocr_engine": "paddle", "gemini_api_key": "", "ocr_workers": None}

        # 更新UI状态
        self._is_processing = True
        self.start_btn.hide()
        self.stop_btn.show()
        self.source_card.setEnabled(False)
        self.target_card.setEnabled(False)
        self.status_label.setText("正在初始化...")
        self.status_label.setStyleSheet("font-size: 11px; color: #DC2626;")

        # Show progress area
        self.progress_area.show()
        self.progress_bar.setValue(0)
        self.progress_status_label.setText("正在初始化...")
        self.progress_status_label.setStyleSheet("font-size: 12px; color: #86868B;")
        for dot in self._step_dots:
            dot.setStyleSheet("font-size: 12px; color: rgba(0, 0, 0, 0.15);")
        for label in self._step_labels:
            label.setStyleSheet("font-size: 11px; color: #86868B;")

        # 创建并启动处理线程
        self._thread = ProcessingThread(
            self.current_project,
            settings.get("ocr_engine", "paddle"),
            settings.get("gemini_api_key", ""),
            settings.get("ocr_workers", None)
        )
        self._thread.progress_updated.connect(self._on_progress)
        self._thread.finished.connect(self._on_finished)
        self._thread.start()

    def _on_stop(self):
        """停止处理"""
        if self._thread and self._thread.isRunning():
            from PyQt6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self, "确认停止",
                "确定要停止处理吗？\n已完成的部分将被保留。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.status_label.setText("正在停止...")
                self._thread.cancel()

    def _on_progress(self, stage: str, current: int, total: int, msg: str):
        """处理进度更新"""
        stage_names = {
            "extract": "提取PDF",
            "ocr": "OCR识别",
            "index": "构建索引",
            "match": "文本匹配"
        }
        stage_name = stage_names.get(stage, stage)

        if total > 0:
            pct = int(current / total * 100)
            status_text = f"{stage_name}: {pct}% ({current}/{total})"
            self.status_label.setText(status_text)
            self.progress_bar.setValue(pct)
            self.progress_status_label.setText(status_text)
        else:
            status_text = f"{stage_name}: {msg}"
            self.status_label.setText(status_text)
            self.progress_status_label.setText(status_text)

        # Update step indicators
        if hasattr(self, '_step_keys') and stage in self._step_keys:
            current_idx = self._step_keys.index(stage)
            for i, key in enumerate(self._step_keys):
                if i < current_idx:
                    self._step_dots[i].setStyleSheet("font-size: 12px; color: #22C55E;")
                    self._step_labels[i].setStyleSheet("font-size: 11px; color: #22C55E;")
                elif i == current_idx:
                    self._step_dots[i].setStyleSheet("font-size: 12px; color: #DC2626;")
                    self._step_labels[i].setStyleSheet("font-size: 11px; color: #1D1D1F; font-weight: 600;")

    def _on_finished(self, success: bool, message: str, match_count: int):
        """处理完成"""
        self._is_processing = False
        self.start_btn.show()
        self.stop_btn.hide()
        self.source_card.setEnabled(True)
        self.target_card.setEnabled(True)

        # Update progress area
        if hasattr(self, 'progress_bar'):
            if success:
                self.progress_bar.setValue(100)
                self.progress_status_label.setText(f"\u2713 处理完成！发现 {match_count} 个匹配")
                self.progress_status_label.setStyleSheet("font-size: 12px; color: #22C55E;")
                for dot in self._step_dots:
                    dot.setStyleSheet("font-size: 12px; color: #22C55E;")
                for label in self._step_labels:
                    label.setStyleSheet("font-size: 11px; color: #22C55E;")
            else:
                self.progress_status_label.setText(f"\u2717 {message}")
                self.progress_status_label.setStyleSheet("font-size: 12px; color: #EF4444;")

        if success:
            self.status_label.setText(f"✓ 处理完成！发现 {match_count} 个匹配")
            self.status_label.setStyleSheet("font-size: 11px; color: #22C55E;")

            # 如果有匹配结果，生成并打开报告
            if match_count > 0:
                self._generate_and_open_report(match_count)
            else:
                self.toast.info("处理完成！没有发现匹配结果")
        else:
            self.status_label.setText(f"✗ {message}")
            self.status_label.setStyleSheet("font-size: 11px; color: #EF4444;")

            # 如果是用户取消，不显示错误通知
            if "取消" not in message:
                self.toast.error(f"处理失败: {message}")

    def _generate_and_open_report(self, match_count: int):
        """生成并打开HTML报告"""
        try:
            from export.html_report import HTMLReportGenerator
            from PyQt6.QtWidgets import QMessageBox
            import os
            import subprocess

            # 生成HTML报告
            html_gen = HTMLReportGenerator(self.current_project)
            html_path = html_gen.generate()
            logger.info(f"报告已生成: {html_path}")

            # 询问用户是否打开报告
            reply = QMessageBox.question(
                self, "处理完成",
                f"处理完成！发现 {match_count} 个匹配结果\n\n是否打开HTML报告？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )

            if reply == QMessageBox.StandardButton.Yes:
                # 打开报告
                subprocess.run(['open', html_path])
                logger.info(f"已打开报告: {html_path}")

            # 自动清空并创建新项目
            self._reset_for_next_project()

        except Exception as e:
            logger.error(f"生成报告失败: {e}")
            self.toast.error(f"生成HTML报告时出错: {str(e)}")

    def _reset_for_next_project(self):
        """重置界面，为下一个项目做准备"""
        try:
            # 清空上传的文件
            self.source_card.clear_files()
            self.target_card.clear_files()

            # 创建新项目
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(new_project_name)

            logger.info(f"已创建新项目: {new_project_name}")
            self.status_label.setText("已准备好处理新项目")
            self.status_label.setStyleSheet("font-size: 11px; color: #86868B;")

        except Exception as e:
            logger.error(f"重置失败: {e}")

    def resizeEvent(self, event):
        """窗口尺寸改变事件 - 更新响应式布局"""
        super().resizeEvent(event)

        # 更新响应式管理器
        if hasattr(self, '_responsive'):
            old_breakpoint = self._responsive.get_breakpoint()
            new_size = event.size()
            self._responsive.update_window_size(new_size.width(), new_size.height())
            new_breakpoint = self._responsive.get_breakpoint()

            # 更新导航栏宽度
            if hasattr(self, 'nav_rail'):
                nav_width = self._responsive.get_nav_width()
                self.nav_rail.setFixedWidth(nav_width)

    def closeEvent(self, event):
        """关闭窗口事件"""
        if self._is_processing:
            from PyQt6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self, "确认退出",
                "正在处理中，确定要退出吗？\n处理将被中断。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        # 停止线程
        if self._thread and self._thread.isRunning():
            self._thread.cancel()
            self._thread.wait(5000)

        event.accept()


def main():
    """测试主窗口"""
    app = QApplication(sys.argv)

    # 设置应用字体
    fonts.setup_application_fonts(app)

    # 创建主窗口
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
