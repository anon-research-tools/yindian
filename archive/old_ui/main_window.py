"""
主窗口
引典软件的主界面 - 现代极简设计
"""
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMessageBox, QStatusBar, QLabel, QFrame, QInputDialog,
    QScrollArea
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QAction

from models.project import Project, ProjectManager, ProjectStatus
from models.document import DocumentType, DocumentManager
from core.error_messages import translate_error, get_error_suggestion, YindianError
from core.version import __version__

from .styles.theme_manager import ThemeManager
from .components.project_selector import ProjectHeader
from .components.workflow_stepper import WorkflowStepper
from .components.file_drop_zone import FileDropZone
from .components.progress_widget import ProgressWidget
from .components.match_preview import MatchPreview
from .dialogs.update_dialog import UpdateChecker


class ProcessingThread(QThread):
    """处理线程"""

    progress_updated = pyqtSignal(str, int, int, str)  # stage, current, total, message
    stage_changed = pyqtSignal(str)  # stage
    match_found = pyqtSignal(dict)  # match data
    finished = pyqtSignal(bool, str)  # success, message

    def __init__(self, project: Project, ocr_engine: str = "paddle",
                 gemini_api_key: str = "", ocr_workers: int = None):
        super().__init__()

        self.project = project
        self.ocr_engine = ocr_engine
        self.gemini_api_key = gemini_api_key
        self.ocr_workers = ocr_workers
        self.pipeline = None
        self._cancelled = False

    def run(self):
        """运行处理"""
        from core.pipeline import ProcessingPipeline

        try:
            self.pipeline = ProcessingPipeline(
                self.project,
                ocr_engine=self.ocr_engine,
                gemini_api_key=self.gemini_api_key,
                ocr_workers=self.ocr_workers
            )

            # 设置回调
            self.pipeline.set_progress_callback(
                lambda stage, current, total, msg:
                self.progress_updated.emit(stage, current, total, msg)
            )

            self.pipeline.set_stage_callback(
                lambda stage: self.stage_changed.emit(stage.value)
            )

            self.pipeline.set_match_callback(
                lambda match: self.match_found.emit(match)
            )

            # 运行流水线
            success = self.pipeline.run_full_pipeline()

            if self._cancelled:
                self.finished.emit(False, "处理已取消")
            elif success:
                self.finished.emit(True, "处理完成")
            else:
                self.finished.emit(False, "处理失败")

        except YindianError as e:
            # Already translated error from our custom exceptions
            self.finished.emit(False, f"错误: {e.message}")
        except Exception as e:
            # Translate generic exceptions to Chinese
            error_msg = translate_error(e)
            self.finished.emit(False, f"错误: {error_msg}")

    def cancel(self):
        """取消处理"""
        self._cancelled = True
        if self.pipeline:
            self.pipeline.cancel()


class MainWindow(QMainWindow):
    """主窗口 - 现代单页仪表板布局"""

    def __init__(self):
        super().__init__()

        # Initialize theme manager
        self.theme_manager = ThemeManager()

        self.project_manager = ProjectManager()
        self.current_project: Project = None
        self._thread = None

        # Match statistics
        self._match_count = 0
        self._high_count = 0
        self._medium_count = 0

        self._init_ui()
        self._init_menubar()
        self._init_statusbar()
        self._connect_signals()
        self._load_projects()

        # Apply theme
        self.setStyleSheet(self.theme_manager.get_stylesheet())

        # Initialize update checker
        self._update_checker = UpdateChecker(self)
        self._update_checker.check_on_startup(delay_ms=3000)

    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle("引典 - 古籍引文匹配系统")
        self.setMinimumSize(1100, 800)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header with project selector
        self.header = ProjectHeader()
        main_layout.addWidget(self.header)

        # Scrollable content area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content_widget = QWidget()
        content_widget.setObjectName("contentArea")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(24)

        # Workflow stepper - Hidden for simplified interface per Pencil design
        self.workflow_stepper = WorkflowStepper()
        self.workflow_stepper.hide()  # Hidden for cleaner UI
        content_layout.addWidget(self.workflow_stepper)

        # File drop zones row
        files_layout = QHBoxLayout()
        files_layout.setSpacing(16)

        # Source files (原书)
        self.source_drop_zone = FileDropZone("原书PDF (待检索文本)", DocumentType.SOURCE)
        files_layout.addWidget(self.source_drop_zone)

        # Target files (古籍)
        self.target_drop_zone = FileDropZone("古籍PDF (待匹配语料)", DocumentType.TARGET)
        files_layout.addWidget(self.target_drop_zone)

        content_layout.addLayout(files_layout)

        # Progress and preview row
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(16)

        # Left: Progress widget
        left_panel = QFrame()
        left_panel.setObjectName("card")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)

        self.progress_widget = ProgressWidget()
        left_layout.addWidget(self.progress_widget)

        left_panel.setStyleSheet("""
            QFrame#card {
                background-color: white;
                border: 1px solid #DEE2E6;
                border-radius: 12px;
            }
        """)
        bottom_layout.addWidget(left_panel)

        # Right: Match preview
        right_panel = QFrame()
        right_panel.setObjectName("card")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)

        self.match_preview = MatchPreview()
        right_layout.addWidget(self.match_preview)

        right_panel.setStyleSheet("""
            QFrame#card {
                background-color: white;
                border: 1px solid #DEE2E6;
                border-radius: 12px;
            }
        """)
        bottom_layout.addWidget(right_panel)

        content_layout.addLayout(bottom_layout, 1)

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area, 1)

        # Initial state: disable work area
        self._set_work_area_enabled(False)

    def _init_menubar(self):
        """初始化菜单栏"""
        menubar = self.menuBar()

        # 文件菜单
        file_menu = menubar.addMenu("文件(&F)")

        new_project_action = QAction("新建项目(&N)", self)
        new_project_action.setShortcut("Ctrl+N")
        new_project_action.triggered.connect(self._on_new_project)
        file_menu.addAction(new_project_action)

        file_menu.addSeparator()

        export_menu = file_menu.addMenu("导出报告(&E)")

        export_html_action = QAction("HTML报告", self)
        export_html_action.triggered.connect(lambda: self._export_report("html"))
        export_menu.addAction(export_html_action)

        export_pdf_action = QAction("PDF报告", self)
        export_pdf_action.triggered.connect(lambda: self._export_report("pdf"))
        export_menu.addAction(export_pdf_action)

        export_excel_action = QAction("Excel报告", self)
        export_excel_action.triggered.connect(lambda: self._export_report("excel"))
        export_menu.addAction(export_excel_action)

        export_word_action = QAction("Word报告", self)
        export_word_action.triggered.connect(lambda: self._export_report("word"))
        export_menu.addAction(export_word_action)

        file_menu.addSeparator()

        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # 项目菜单
        project_menu = menubar.addMenu("项目(&P)")

        start_action = QAction("开始处理(&S)", self)
        start_action.setShortcut("Ctrl+R")
        start_action.triggered.connect(self._on_start_processing)
        project_menu.addAction(start_action)

        stop_action = QAction("停止处理(&T)", self)
        stop_action.triggered.connect(self._on_stop_processing)
        project_menu.addAction(stop_action)

        project_menu.addSeparator()

        batch_action = QAction("批量处理(&B)...", self)
        batch_action.setShortcut("Ctrl+B")
        batch_action.triggered.connect(self._show_batch_dialog)
        project_menu.addAction(batch_action)

        project_menu.addSeparator()

        clear_cache_action = QAction("清除缓存(&C)", self)
        clear_cache_action.triggered.connect(self._on_clear_cache)
        project_menu.addAction(clear_cache_action)

        delete_project_action = QAction("删除项目(&D)", self)
        delete_project_action.triggered.connect(self._on_delete_project)
        project_menu.addAction(delete_project_action)

        project_menu.addSeparator()

        settings_action = QAction("设置(&S)...", self)
        settings_action.triggered.connect(self._show_settings)
        project_menu.addAction(settings_action)

        # 帮助菜单
        help_menu = menubar.addMenu("帮助(&H)")

        check_update_action = QAction("检查更新(&U)...", self)
        check_update_action.triggered.connect(self._check_for_updates)
        help_menu.addAction(check_update_action)

        help_menu.addSeparator()

        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _init_statusbar(self):
        """初始化状态栏"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        self.status_label = QLabel("就绪")
        self.statusbar.addWidget(self.status_label)

    def _show_error_dialog(self, title: str, message: str, details: str = None):
        """
        显示错误对话框

        Args:
            title: 对话框标题
            message: 主要错误消息
            details: 详细技术信息（可选）
        """
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle(title)
        msg.setText(message)
        if details:
            msg.setDetailedText(details)
        msg.exec()

    def _show_warning_dialog(self, title: str, message: str, suggestion: str = None):
        """
        显示警告对话框

        Args:
            title: 对话框标题
            message: 主要警告消息
            suggestion: 解决建议（可选）
        """
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle(title)
        if suggestion:
            msg.setText(f"{message}\n\n建议: {suggestion}")
        else:
            msg.setText(message)
        msg.exec()

    def _connect_signals(self):
        """连接信号"""
        # Header signals
        self.header.project_selected.connect(self._on_project_selected)
        self.header.new_project_requested.connect(self._on_new_project)
        self.header.settings_requested.connect(self._show_settings)
        self.header.recent_project_selected.connect(self._on_recent_project_selected)

        # File drop zone signals
        self.source_drop_zone.files_added.connect(
            lambda paths: self._on_files_added(paths, "source")
        )
        self.source_drop_zone.file_removed.connect(self._on_file_removed)

        self.target_drop_zone.files_added.connect(
            lambda paths: self._on_files_added(paths, "target")
        )
        self.target_drop_zone.file_removed.connect(self._on_file_removed)

        # Progress widget signals
        self.progress_widget.start_requested.connect(self._on_start_processing)
        self.progress_widget.stop_requested.connect(self._on_stop_processing)
        self.progress_widget.export_requested.connect(self._export_report)

    def _load_projects(self):
        """加载项目列表"""
        projects = self.project_manager.list_projects()
        self.header.set_projects(projects)

    def _set_work_area_enabled(self, enabled: bool):
        """设置工作区启用状态"""
        self.source_drop_zone.setEnabled(enabled)
        self.target_drop_zone.setEnabled(enabled)
        self.progress_widget.setEnabled(enabled)
        self.workflow_stepper.setEnabled(enabled)
        self.match_preview.setEnabled(enabled)

        if not enabled:
            self.workflow_stepper.reset()
            self.progress_widget.reset()
            self.match_preview.reset()

    def _on_project_selected(self, project: Project):
        """项目被选中"""
        if not project:
            self.current_project = None
            self._set_work_area_enabled(False)
            return

        self.current_project = project

        # Add to recent projects
        self.header.add_to_recent(project)

        # Update file panels
        self._refresh_file_lists()

        # Update workflow stepper based on project status
        self._update_workflow_status()

        # Update progress stats
        if project.total_matches > 0:
            self.progress_widget.update_stats(
                project.total_matches,
                project.high_confidence_count,
                project.medium_confidence_count,
                project.low_confidence_count
            )

        # Enable work area
        self._set_work_area_enabled(True)

        self.status_label.setText(f"已打开项目: {project.name}")

    def _on_recent_project_selected(self, project_path: str):
        """最近项目被选中"""
        try:
            # Load the project from the path
            project = self.project_manager.load_project(project_path)
            if project:
                # Select the project in the combo box
                self.header.select_project(project)
                self.status_label.setText(f"已打开最近项目: {project.name}")
            else:
                self._show_warning_dialog(
                    "打开项目失败",
                    f"无法加载项目: {project_path}",
                    suggestion="项目文件可能已被删除或移动"
                )
        except Exception as e:
            error_msg = translate_error(e)
            self._show_error_dialog(
                "打开项目失败",
                f"加载最近项目时出错: {error_msg}",
                details=str(e)
            )

    def _refresh_file_lists(self):
        """刷新文件列表"""
        if not self.current_project:
            self.source_drop_zone.set_documents([])
            self.target_drop_zone.set_documents([])
            return

        doc_manager = DocumentManager(self.current_project.db_path)

        # Load documents
        source_docs = doc_manager.get_source_documents()
        target_docs = doc_manager.get_target_documents()

        self.source_drop_zone.set_documents(source_docs)
        self.target_drop_zone.set_documents(target_docs)

    def _update_workflow_status(self):
        """更新工作流状态"""
        if not self.current_project:
            self.workflow_stepper.reset()
            return

        status = self.current_project.status
        stage_map = {
            ProjectStatus.NEW: "upload",
            ProjectStatus.EXTRACTING: "upload",
            ProjectStatus.OCR_RUNNING: "ocr",
            ProjectStatus.INDEXING: "index",
            ProjectStatus.MATCHING: "match",
            ProjectStatus.COMPLETED: "complete",
            ProjectStatus.ERROR: "upload",
        }
        self.workflow_stepper.set_step_by_stage(stage_map.get(status, "upload"))

        if status == ProjectStatus.ERROR:
            self.workflow_stepper.set_step_error(0)

    def _on_new_project(self):
        """创建新项目"""
        name, ok = QInputDialog.getText(
            self,
            "新建项目",
            "请输入项目名称:",
            text="新项目"
        )

        if ok and name:
            try:
                project = self.project_manager.create_project(name)
                self._load_projects()
                self.header.select_project(project)
                self.status_label.setText(f"已创建项目: {project.name}")
            except Exception as e:
                error_msg = translate_error(e)
                suggestion = get_error_suggestion(e)
                self._show_error_dialog(
                    "创建项目失败",
                    error_msg,
                    details=str(e) if str(e) != error_msg else None
                )

    def _on_files_added(self, file_paths: list, doc_type: str):
        """文件被添加"""
        if not self.current_project:
            return

        from core.pipeline import ProcessingPipeline

        dtype = DocumentType.SOURCE if doc_type == "source" else DocumentType.TARGET

        pipeline = ProcessingPipeline(self.current_project)

        for path in file_paths:
            try:
                doc = pipeline.add_document(path, dtype)
                self.status_label.setText(f"已添加: {doc.display_name}")
            except YindianError as e:
                self._show_warning_dialog(
                    "添加文件失败",
                    f"无法添加文件: {os.path.basename(path)}\n{e.message}",
                    suggestion=get_error_suggestion(e.original_error) if e.original_error else None
                )
            except Exception as e:
                error_msg = translate_error(e)
                suggestion = get_error_suggestion(e)
                self._show_warning_dialog(
                    "添加文件失败",
                    f"无法添加文件: {os.path.basename(path)}\n{error_msg}",
                    suggestion=suggestion
                )

        # Refresh file lists
        self._refresh_file_lists()

        # Update workflow to show upload complete
        self.workflow_stepper.set_step_by_stage("upload")

    def _on_file_removed(self, doc_id: int):
        """文件被移除"""
        if not self.current_project:
            return

        reply = QMessageBox.question(
            self,
            "确认",
            "确定要移除此文件吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                doc_manager = DocumentManager(self.current_project.db_path)
                doc_manager.delete_document(doc_id)
                self._refresh_file_lists()
                self.status_label.setText("文件已移除")
            except Exception as e:
                error_msg = translate_error(e)
                self._show_warning_dialog("移除文件失败", error_msg)

    def _on_start_processing(self):
        """开始处理"""
        if not self.current_project:
            QMessageBox.warning(self, "警告", "请先选择项目")
            return

        if self._thread and self._thread.isRunning():
            return

        # Reset stats
        self._match_count = 0
        self._high_count = 0
        self._medium_count = 0

        # Reset UI
        self.match_preview.clear()
        self.progress_widget.reset()

        # Load settings
        from .dialogs.settings_dialog import load_settings
        settings = load_settings()
        ocr_engine = settings.get("ocr_engine", "paddle")
        gemini_api_key = settings.get("gemini_api_key", "")
        ocr_workers = settings.get("ocr_workers", None)

        # Update UI state
        self.progress_widget.set_processing(True)

        # Create and start thread
        self._thread = ProcessingThread(
            self.current_project, ocr_engine, gemini_api_key, ocr_workers
        )
        self._thread.progress_updated.connect(self._on_progress_updated)
        self._thread.stage_changed.connect(self._on_stage_changed)
        self._thread.match_found.connect(self._on_match_found)
        self._thread.finished.connect(self._on_processing_finished)
        self._thread.start()

    def _on_stop_processing(self):
        """停止处理"""
        if self._thread and self._thread.isRunning():
            self._thread.cancel()
            self._thread.wait(5000)

            self.progress_widget.set_processing(False)
            self.progress_widget.set_status("已停止")

    def _on_progress_updated(self, stage: str, current: int, total: int, message: str):
        """进度更新"""
        self.progress_widget.update_progress(current, total, stage, message)

    def _on_stage_changed(self, stage: str):
        """阶段变更"""
        self.workflow_stepper.set_step_by_stage(stage)

    def _on_match_found(self, match: dict):
        """发现匹配"""
        self._match_count += 1
        confidence = match.get('confidence', 0)

        if confidence >= 0.9:
            self._high_count += 1
        elif confidence >= 0.6:
            self._medium_count += 1

        # Update preview
        self.match_preview.add_match(match)

        # Update stats
        self.progress_widget.update_stats(
            self._match_count,
            self._high_count,
            self._medium_count
        )

    def _on_processing_finished(self, success: bool, message: str):
        """处理完成"""
        self.progress_widget.set_complete(success)

        if success:
            self.match_preview.set_complete(self._match_count, self._high_count)
            self.workflow_stepper.set_step_by_stage("complete")

            # Reload project to update stats
            self.current_project = self.project_manager.load_project(
                self.current_project.project_dir
            )
        else:
            self.workflow_stepper.set_step_error(
                self.workflow_stepper._current_step
            )

        self.status_label.setText(message)

    def _on_clear_cache(self):
        """清除缓存"""
        if not self.current_project:
            return

        reply = QMessageBox.question(
            self,
            "确认",
            "确定要清除项目缓存吗？\n这将删除所有提取的图片和OCR结果。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            import shutil

            # Clear directories
            for dir_path in [
                self.current_project.images_dir,
                self.current_project.ocr_dir,
                self.current_project.index_dir
            ]:
                if os.path.exists(dir_path):
                    shutil.rmtree(dir_path)
                    os.makedirs(dir_path)

            self.status_label.setText("缓存已清除")
            self.workflow_stepper.reset()
            self.progress_widget.reset()
            self.match_preview.reset()

    def _on_delete_project(self):
        """删除项目"""
        if not self.current_project:
            return

        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除项目 '{self.current_project.name}' 吗？\n此操作不可恢复！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.project_manager.delete_project(self.current_project)
                self.current_project = None
                self._load_projects()
                self._set_work_area_enabled(False)
                self.status_label.setText("项目已删除")
            except Exception as e:
                error_msg = translate_error(e)
                self._show_error_dialog("删除项目失败", error_msg, details=str(e))

    def _export_report(self, format_type: str):
        """导出报告"""
        if not self.current_project:
            QMessageBox.warning(self, "警告", "请先选择项目")
            return

        from export.html_report import HTMLReportGenerator, get_available_templates, get_template_display_names
        from export.excel_report import ExcelReportGenerator
        from export.word_report import WordReportGenerator
        from export.pdf_report import PDFReportGenerator, is_pdf_export_available

        try:
            if format_type == "html":
                # 获取可用模板
                templates = get_available_templates()
                display_names = get_template_display_names()

                # 如果有多个模板可选，显示选择对话框
                if len(templates) > 1:
                    template_options = [display_names.get(t, t) for t in templates]
                    selected, ok = QInputDialog.getItem(
                        self,
                        "选择HTML模板",
                        "请选择报告模板:",
                        template_options,
                        0,  # 默认选中第一项
                        False  # 不可编辑
                    )
                    if not ok:
                        return

                    # 根据显示名称找回模板名称
                    selected_idx = template_options.index(selected)
                    template = templates[selected_idx]
                else:
                    template = "native"

                generator = HTMLReportGenerator(self.current_project)
                output_path = generator.generate(template=template)

            elif format_type == "pdf":
                if not is_pdf_export_available():
                    QMessageBox.warning(
                        self,
                        "PDF导出不可用",
                        "PDF导出需要安装 weasyprint 库。\n\n"
                        "请在终端运行:\npip install weasyprint"
                    )
                    return
                generator = PDFReportGenerator(self.current_project)
                output_path = generator.generate()
            elif format_type == "excel":
                generator = ExcelReportGenerator(self.current_project)
                output_path = generator.generate()
            elif format_type == "word":
                generator = WordReportGenerator(self.current_project)
                output_path = generator.generate()
            else:
                return

            QMessageBox.information(
                self,
                "导出成功",
                f"报告已导出到:\n{output_path}"
            )

            # Open file
            import subprocess
            import sys

            if sys.platform == "darwin":
                subprocess.run(["open", output_path])
            elif sys.platform == "win32":
                os.startfile(output_path)
            else:
                subprocess.run(["xdg-open", output_path])

        except Exception as e:
            error_msg = translate_error(e)
            suggestion = get_error_suggestion(e)
            self._show_error_dialog(
                "导出失败",
                error_msg,
                details=str(e) if str(e) != error_msg else None
            )

    def _show_settings(self):
        """显示设置对话框"""
        from .dialogs.settings_dialog import SettingsDialog

        dialog = SettingsDialog(self)
        if dialog.exec():
            self.status_label.setText("设置已保存")

    def _show_batch_dialog(self):
        """显示批量处理对话框"""
        from .dialogs.batch_dialog import BatchDialog

        dialog = BatchDialog(self)
        dialog.exec()

        # Refresh project list after batch processing
        self._load_projects()

    def _check_for_updates(self):
        """手动检查更新"""
        self._update_checker.show_check_dialog()

    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self,
            "关于引典",
            f"""<h2>引典</h2>
            <p>古籍引文匹配系统</p>
            <p>版本: {__version__}</p>
            <hr>
            <p>功能:</p>
            <ul>
            <li>PDF页面提取</li>
            <li>古籍OCR识别 (PaddleOCR / Gemini)</li>
            <li>多策略文本匹配 (Whoosh + SimHash)</li>
            <li>HTML/PDF/Excel/Word报告导出</li>
            </ul>
            <hr>
            <p>面向图书馆、档案馆工作人员</p>
            <p><small>设置中可切换OCR引擎</small></p>
            """
        )

    def closeEvent(self, event):
        """关闭事件"""
        # Stop processing
        if self._thread and self._thread.isRunning():
            self._thread.cancel()
            self._thread.wait(5000)
        event.accept()
