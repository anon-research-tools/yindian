"""
Main window for 引典 - macOS native style.

Integrates navigation, views, and processing pipeline.
"""
import os
import subprocess
from datetime import datetime

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QStackedWidget,
    QApplication, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QShortcut, QKeySequence

from models.project import Project, ProjectManager
from models.document import DocumentType
from core.logging_config import get_logger

from ui.design.tokens import Tokens
from ui.design.theme import Theme
from ui.widgets.nav_rail import NavRail
from ui.views.home_view import HomeView
from ui.views.history_view import HistoryView

logger = get_logger("main_window")


class ProcessingThread(QThread):
    """
    Background thread for running the processing pipeline.

    Signals:
        progress_updated(str, int, int, str): stage, current, total, message
        finished(bool, str, int): success, message, match_count
    """

    progress_updated = pyqtSignal(str, int, int, str)
    finished = pyqtSignal(bool, str, int)

    def __init__(
        self,
        project: Project,
        ocr_engine: str = "paddle",
        gemini_api_key: str = "",
        ocr_workers: int = None,
        preprocess_enabled: bool = False,
        preprocess_denoise: bool = True,
        preprocess_binarize: bool = True,
        preprocess_deskew: bool = False,
    ):
        super().__init__()
        self.project = project
        self.ocr_engine = ocr_engine
        self.gemini_api_key = gemini_api_key
        self.ocr_workers = ocr_workers
        self.preprocess_enabled = preprocess_enabled
        self.preprocess_denoise = preprocess_denoise
        self.preprocess_binarize = preprocess_binarize
        self.preprocess_deskew = preprocess_deskew
        self.pipeline = None
        self._cancelled = False
        self._match_count = 0

    def run(self):
        """Run the processing pipeline."""
        try:
            from core.pipeline import ProcessingPipeline

            self.pipeline = ProcessingPipeline(
                self.project,
                ocr_engine=self.ocr_engine,
                gemini_api_key=self.gemini_api_key,
                ocr_workers=self.ocr_workers,
                preprocess_enabled=self.preprocess_enabled,
                preprocess_denoise=self.preprocess_denoise,
                preprocess_binarize=self.preprocess_binarize,
                preprocess_deskew=self.preprocess_deskew,
            )

            # Set up progress callback
            self.pipeline.set_progress_callback(
                lambda stage, current, total, msg:
                self.progress_updated.emit(stage, current, total, msg)
            )

            # Set up match callback for counting
            def match_callback(match_dict):
                self._match_count += 1
            self.pipeline.set_match_callback(match_callback)

            # Run pipeline
            success = self.pipeline.run_full_pipeline()

            if self._cancelled:
                self.finished.emit(False, "处理已取消", 0)
            elif success:
                self.finished.emit(True, "处理完成", self._match_count)
            else:
                self.finished.emit(False, "处理失败", 0)

        except Exception as e:
            error_msg = f"处理出错: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.finished.emit(False, error_msg, 0)

    def cancel(self):
        """Cancel the running pipeline."""
        self._cancelled = True
        if self.pipeline:
            try:
                self.pipeline.cancel()
            except Exception:
                pass


class MainWindow(QMainWindow):
    """
    Main application window.

    Layout:
    - Left: 72px dark navigation rail
    - Right: Content area with stacked pages
    """

    def __init__(self):
        super().__init__()

        self.project_manager = ProjectManager()
        self.current_project: Project = None
        self._thread = None
        self._is_processing = False

        self._init_ui()
        self._init_project()
        self._init_shortcuts()

    def _init_ui(self):
        """Initialize the main UI."""
        c = Tokens.colors
        s = Tokens.spacing

        # Window settings
        self.setWindowTitle("引典")
        self.setMinimumSize(s.WINDOW_MIN_WIDTH, s.WINDOW_MIN_HEIGHT)
        self.resize(s.WINDOW_DEFAULT_WIDTH, s.WINDOW_DEFAULT_HEIGHT)

        # Center on screen
        self._center_window()

        # Apply global stylesheet
        self.setStyleSheet(Theme.get_stylesheet())

        # Central widget
        central = QWidget()
        central.setStyleSheet(f"background-color: {c.BG_WINDOW};")
        self.setCentralWidget(central)

        # Main layout (horizontal: nav + content)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # === Left navigation rail ===
        self.nav = NavRail()
        self.nav.page_changed.connect(self._on_page_changed)
        main_layout.addWidget(self.nav)

        # === Right content area ===
        self.content_stack = QStackedWidget()

        # Create pages
        self.home_view = HomeView()
        self.home_view.start_requested.connect(self._on_start)
        self.home_view.stop_requested.connect(self._on_stop)
        self.home_view.source_files_added.connect(self._on_source_files)
        self.home_view.target_files_added.connect(self._on_target_files)

        self.history_view = HistoryView(self.project_manager)
        self.history_view.report_requested.connect(self._on_report_requested)

        self.content_stack.addWidget(self.home_view)
        self.content_stack.addWidget(self.history_view)

        main_layout.addWidget(self.content_stack, 1)

    def _center_window(self):
        """Center window on screen."""
        screen = QApplication.primaryScreen()
        if screen:
            avail = screen.availableGeometry()
            x = avail.x() + (avail.width() - self.width()) // 2
            y = avail.y() + (avail.height() - self.height()) // 2
            self.move(x, y)

    def _init_project(self):
        """Initialize a new project."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(project_name)
            logger.info(f"创建新项目: {project_name}")
        except Exception as e:
            logger.warning(f"初始化项目失败: {e}")

    def _init_shortcuts(self):
        """Set up keyboard shortcuts."""
        QShortcut(QKeySequence("Ctrl+Return"), self).activated.connect(self._on_start)
        QShortcut(QKeySequence("Esc"), self).activated.connect(self._on_stop)
        QShortcut(QKeySequence("Ctrl+,"), self).activated.connect(self._show_settings)
        QShortcut(QKeySequence("Ctrl+H"), self).activated.connect(
            lambda: self.nav.set_active_page('history')
        )

    # === Navigation ===

    def _on_page_changed(self, page: str):
        """Handle navigation page change."""
        if page == 'settings':
            self._show_settings()
        elif page == 'help':
            self._open_help()
        else:
            idx = {'home': 0, 'history': 1}.get(page, 0)
            self.content_stack.setCurrentIndex(idx)
            if page == 'history':
                self.history_view.refresh_history()

    def _show_settings(self):
        """Open settings dialog."""
        try:
            from ui.dialogs.settings_dialog import SettingsDialog
            dialog = SettingsDialog(self)
            dialog.exec()
        except Exception as e:
            logger.error(f"无法打开设置: {e}")

    def _open_help(self):
        """Open help documentation."""
        import webbrowser
        help_path = os.path.join(os.path.dirname(__file__), "..", "docs", "help.html")
        if os.path.exists(help_path):
            # 使用 webbrowser 模块，跨平台兼容
            webbrowser.open(f"file://{os.path.abspath(help_path)}")

    # === File handling ===

    def _on_source_files(self, files: list):
        """Handle source files added."""
        self._add_files_to_project(files, DocumentType.SOURCE)

    def _on_target_files(self, files: list):
        """Handle target files added."""
        self._add_files_to_project(files, DocumentType.TARGET)

    def _add_files_to_project(self, files: list, doc_type: DocumentType):
        """Add files to the current project."""
        if not self.current_project:
            self.home_view.set_status("错误：项目未初始化", "error")
            return

        try:
            from core.pipeline import ProcessingPipeline
            pipeline = ProcessingPipeline(self.current_project)

            success_count = 0
            for path in files:
                try:
                    pipeline.add_document(path, doc_type)
                    success_count += 1
                except Exception as e:
                    logger.warning(f"添加文件失败 {path}: {e}")

            type_name = "原书" if doc_type == DocumentType.SOURCE else "古籍库"
            if success_count > 0:
                self.home_view.set_status(f"已添加 {success_count} 个{type_name}文件", "success")

        except Exception as e:
            self.home_view.set_status(f"添加文件失败: {str(e)}", "error")

    # === Processing ===

    def _on_start(self):
        """Start processing."""
        source_files = self.home_view.get_source_files()
        target_files = self.home_view.get_target_files()

        if not source_files:
            QMessageBox.warning(self, "提示", "请先添加原书 PDF 文件")
            return
        if not target_files:
            QMessageBox.warning(self, "提示", "请先添加古籍库 PDF 文件")
            return
        if self._is_processing:
            return

        # Confirm dialog
        reply = QMessageBox.question(
            self, "确认开始",
            f"即将处理 {len(source_files) + len(target_files)} 个文件\n\n"
            f"原书: {len(source_files)} 个\n"
            f"古籍库: {len(target_files)} 个\n\n"
            "是否继续？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        # Load settings
        try:
            from ui.dialogs.settings_dialog import load_settings
            settings = load_settings()
        except Exception:
            settings = {
                "ocr_engine": "paddle",
                "gemini_api_key": "",
                "ocr_workers": None,
                "preprocess_enabled": False,
                "preprocess_denoise": True,
                "preprocess_binarize": True,
                "preprocess_deskew": False,
            }

        # Update UI state
        self._is_processing = True
        self.home_view.set_processing_state(True)
        self.home_view.set_status("正在初始化...", "accent")

        # Create and start processing thread
        self._thread = ProcessingThread(
            self.current_project,
            settings.get("ocr_engine", "paddle"),
            settings.get("gemini_api_key", ""),
            settings.get("ocr_workers", None),
            settings.get("preprocess_enabled", False),
            settings.get("preprocess_denoise", True),
            settings.get("preprocess_binarize", True),
            settings.get("preprocess_deskew", False),
        )
        self._thread.progress_updated.connect(self._on_progress)
        self._thread.finished.connect(self._on_finished)
        self._thread.start()

    def _on_stop(self):
        """Stop processing."""
        if self._thread and self._thread.isRunning():
            reply = QMessageBox.question(
                self, "确认停止",
                "确定要停止处理吗？\n已完成的部分将被保留。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.home_view.set_status("正在停止...", "accent")
                self._thread.cancel()

    def _on_progress(self, stage: str, current: int, total: int, msg: str):
        """Handle progress updates."""
        stage_names = {
            "extract": "提取PDF",
            "ocr": "OCR识别",
            "index": "构建索引",
            "match": "文本匹配"
        }
        stage_name = stage_names.get(stage, stage)

        if total > 0:
            pct = int(current / total * 100)
            display_msg = f"{stage_name}: {pct}% ({current}/{total})"
        else:
            display_msg = f"{stage_name}: {msg}"

        self.home_view.update_progress(stage, current, total, display_msg)

    def _on_finished(self, success: bool, message: str, match_count: int):
        """Handle processing completion."""
        self._is_processing = False
        self.home_view.set_processing_state(False)

        if success:
            self.home_view.set_complete(match_count)

            if match_count > 0:
                self._generate_and_open_report(match_count)

            # Reset for new project after delay
            QTimer.singleShot(2000, self._reset_for_next_project)
        else:
            self.home_view.set_error(message)

    def _generate_and_open_report(self, match_count: int):
        """Generate and offer to open the report."""
        try:
            from export.html_report import HTMLReportGenerator

            html_gen = HTMLReportGenerator(self.current_project)
            html_path = html_gen.generate()

            reply = QMessageBox.question(
                self, "处理完成",
                f"发现 {match_count} 个匹配结果\n\n是否打开HTML报告？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )

            if reply == QMessageBox.StandardButton.Yes:
                subprocess.run(['open', html_path])

        except Exception as e:
            logger.error(f"生成报告失败: {e}")

    def _reset_for_next_project(self):
        """Reset UI for a new project."""
        try:
            self.home_view.reset_for_new_project()

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(new_project_name)

            logger.info(f"创建新项目: {new_project_name}")
        except Exception as e:
            logger.error(f"重置失败: {e}")

    def _on_report_requested(self, project: Project):
        """Open report for a history project."""
        output_dir = project.output_dir
        if not os.path.exists(output_dir):
            QMessageBox.warning(self, "提示", "该项目的报告不存在")
            return

        report_files = [f for f in os.listdir(output_dir) if f.endswith('.html')]
        if not report_files:
            QMessageBox.warning(self, "提示", "未找到HTML报告")
            return

        report_path = os.path.join(output_dir, report_files[0])
        subprocess.run(['open', report_path])

    # === Window events ===

    def closeEvent(self, event):
        """Handle window close."""
        if self._is_processing:
            reply = QMessageBox.question(
                self, "确认退出",
                "正在处理中，确定要退出吗？\n处理将被中断。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        if self._thread and self._thread.isRunning():
            self._thread.cancel()
            self._thread.wait(5000)

        event.accept()
