"""
Ink Main Window - 東方雅韻风格主窗口
引典 - 古籍引文匹配系统
"""
import os
import sys
from datetime import datetime

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget, QProgressBar,
    QApplication, QSizePolicy, QGraphicsDropShadowEffect, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSize
from PyQt6.QtGui import QFont, QColor, QPainter, QLinearGradient, QBrush

from models.project import Project, ProjectManager
from models.document import DocumentType
from core.logging_config import get_logger

from ui.styles.ink_theme import get_ink_theme, InkTheme
from ui.components.ink_navigation import InkNavigation
from ui.components.ink_upload_card import InkUploadCard

logger = get_logger("ink_main_window")


class ProcessingThread(QThread):
    """处理线程"""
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


class InkMainWindow(QMainWindow):
    """
    東方雅韻风格主窗口
    
    布局结构：
    - 左侧：深色导航栏 (80px)
    - 右侧：宣纸色内容区
      - 顶部：标题区
      - 中部：双卡片上传区
      - 底部：操作区 + 进度区
    """
    
    def __init__(self):
        super().__init__()
        self.theme = get_ink_theme()
        self.project_manager = ProjectManager()
        self.current_project: Project = None
        self._thread = None
        self._is_processing = False
        
        self._init_ui()
        self._init_project()
        self._init_shortcuts()
        
    def _init_ui(self):
        """初始化界面"""
        c = self.theme.colors
        f = self.theme.FONTS
        
        # 窗口设置
        self.setWindowTitle("引典 - 古籍引文匹配系统")
        self.setMinimumSize(1100, 700)
        self.resize(1400, 900)
        
        # 居中显示
        self._center_window()
        
        # 应用主题样式表
        self.setStyleSheet(self.theme.get_stylesheet())
        
        # 中央容器
        central = QWidget()
        central.setStyleSheet(f"background-color: {c['bg-main']};")
        self.setCentralWidget(central)
        
        # 主布局
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === 左侧导航栏 ===
        self.nav = InkNavigation()
        self.nav.page_changed.connect(self._on_page_changed)
        main_layout.addWidget(self.nav)
        
        # === 右侧内容区 ===
        self.content_stack = QStackedWidget()
        
        # 创建页面
        self.home_page = self._create_home_page()
        # 历史页面使用现有的
        from ui.pages.history_page import HistoryPage
        self.history_page = HistoryPage(self.project_manager, self)
        
        self.content_stack.addWidget(self.home_page)
        self.content_stack.addWidget(self.history_page)
        
        self.history_page.report_requested.connect(self._on_report_requested)
        self.history_page.project_selected.connect(self._on_project_selected)
        
        main_layout.addWidget(self.content_stack, 1)
        
    def _center_window(self):
        """窗口居中"""
        from PyQt6.QtGui import QScreen
        screen = QApplication.primaryScreen()
        if screen:
            avail = screen.availableGeometry()
            x = avail.x() + (avail.width() - self.width()) // 2
            y = avail.y() + (avail.height() - self.height()) // 2
            self.move(x, y)
            
    def _create_home_page(self) -> QWidget:
        """创建主页"""
        c = self.theme.colors
        f = self.theme.FONTS
        
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(48, 24, 48, 16)
        layout.setSpacing(0)
        
        # === 标题区 ===
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 主标题 - 使用文楷
        title = QLabel("引典 · 引文智能匹配")
        title_font = QFont(f['display'], 36)
        title_font.setWeight(QFont.Weight.Medium)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {c['text-primary']};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)
        
        # 副标题
        subtitle = QLabel("古籍文献 · 智能比对 · 精准溯源")
        subtitle_font = QFont(f['body'], 14)
        subtitle.setFont(subtitle_font)
        subtitle.setStyleSheet(f"color: {c['text-muted']};")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        layout.addSpacing(24)
        
        # === 卡片区域（使用容器限制最大宽度） ===
        cards_outer = QWidget()
        cards_outer_layout = QHBoxLayout(cards_outer)
        cards_outer_layout.setContentsMargins(0, 0, 0, 0)
        cards_outer_layout.addStretch(1)
        
        cards_widget = QWidget()
        cards_widget.setMaximumWidth(1000)  # 限制最大宽度
        cards_layout = QHBoxLayout(cards_widget)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(32)
        
        # 原书卡片 - 朱砂色
        self.source_card = InkUploadCard(
            card_type="source",
            title="原书文献",
            subtitle="待比对的古籍原文",
            icon="📖",
            accent_color=c['primary']
        )
        self.source_card.setMinimumWidth(360)
        self.source_card.setMaximumWidth(480)
        self.source_card.files_added.connect(self._on_source_files)
        cards_layout.addWidget(self.source_card, 1)
        
        # 古籍库卡片 - 靛青色
        self.target_card = InkUploadCard(
            card_type="target",
            title="古籍库",
            subtitle="参考文献库",
            icon="📚",
            accent_color=c['info']
        )
        self.target_card.setMinimumWidth(360)
        self.target_card.setMaximumWidth(480)
        self.target_card.files_added.connect(self._on_target_files)
        cards_layout.addWidget(self.target_card, 1)
        
        cards_outer_layout.addWidget(cards_widget)
        cards_outer_layout.addStretch(1)
        
        layout.addWidget(cards_outer)
        
        # === 操作区 ===
        action_widget = QWidget()
        action_layout = QVBoxLayout(action_widget)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(16)
        action_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(16)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 开始按钮
        self.start_btn = QPushButton("开始匹配")
        self.start_btn.setObjectName("inkPrimary")
        self.start_btn.setFixedSize(200, 48)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        start_font = QFont(f['ui'], 15)
        start_font.setWeight(QFont.Weight.Medium)
        self.start_btn.setFont(start_font)
        self.start_btn.clicked.connect(self._on_start)
        btn_layout.addWidget(self.start_btn)
        
        # 停止按钮（初始隐藏）
        self.stop_btn = QPushButton("停止处理")
        self.stop_btn.setObjectName("inkSecondary")
        self.stop_btn.setFixedSize(140, 48)
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.clicked.connect(self._on_stop)
        self.stop_btn.hide()
        btn_layout.addWidget(self.stop_btn)
        
        action_layout.addLayout(btn_layout)
        
        # 状态标签
        self.status_label = QLabel("准备就绪")
        status_font = QFont(f['ui'], 12)
        self.status_label.setFont(status_font)
        self.status_label.setStyleSheet(f"color: {c['text-muted']};")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_layout.addWidget(self.status_label)
        
        layout.addWidget(action_widget)
        layout.addSpacing(12)
        
        # === 进度区域 ===
        self.progress_widget = self._create_progress_widget()
        self.progress_widget.hide()
        layout.addWidget(self.progress_widget)
        
        # === 底部 ===
        footer = QWidget()
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(0, 0, 0, 0)
        
        # 左侧提示
        hint = QLabel("支持 PDF 格式 · 自动 OCR 识别 · 智能文本匹配")
        hint_font = QFont(f['ui'], 11)
        hint.setFont(hint_font)
        hint.setStyleSheet(f"color: {c['text-muted']};")
        footer_layout.addWidget(hint)
        
        footer_layout.addStretch()
        
        # 右侧版本
        version = QLabel("v2.0")
        version_font = QFont(f['ui'], 11)
        version.setFont(version_font)
        version.setStyleSheet(f"color: {c['text-muted']};")
        footer_layout.addWidget(version)
        
        layout.addWidget(footer)
        
        return page
        
    def _create_progress_widget(self) -> QWidget:
        """创建进度显示组件"""
        c = self.theme.colors
        f = self.theme.FONTS
        
        widget = QFrame()
        widget.setObjectName("inkCard")
        widget.setFixedHeight(140)
        widget.setStyleSheet(f"""
            QFrame#inkCard {{
                background-color: {c['bg-card']};
                border: 1px solid {c['border-default']};
                border-radius: 16px;
            }}
        """)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)
        
        # 步骤指示器
        steps_widget = QWidget()
        steps_layout = QHBoxLayout(steps_widget)
        steps_layout.setContentsMargins(0, 0, 0, 0)
        steps_layout.setSpacing(0)
        
        self._step_labels = []
        self._step_dots = []
        step_names = ["提取", "识别", "索引", "匹配"]
        self._step_keys = ["extract", "ocr", "index", "match"]
        
        for i, name in enumerate(step_names):
            if i > 0:
                line = QFrame()
                line.setFixedHeight(2)
                line.setStyleSheet(f"background-color: {c['border-default']}; border: none;")
                steps_layout.addWidget(line, 1)
            
            step_container = QWidget()
            step_v = QVBoxLayout(step_container)
            step_v.setContentsMargins(0, 0, 0, 0)
            step_v.setSpacing(6)
            step_v.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            dot = QLabel("●")
            dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
            dot_font = QFont(f['ui'], 10)
            dot.setFont(dot_font)
            dot.setStyleSheet(f"color: {c['text-muted']};")
            self._step_dots.append(dot)
            step_v.addWidget(dot)
            
            label = QLabel(name)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label_font = QFont(f['ui'], 11)
            label.setFont(label_font)
            label.setStyleSheet(f"color: {c['text-muted']};")
            self._step_labels.append(label)
            step_v.addWidget(label)
            
            steps_layout.addWidget(step_container)
            
        layout.addWidget(steps_widget)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {c['border-default']};
                border: none;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {c['primary']};
                border-radius: 4px;
            }}
        """)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        # 进度文字
        self.progress_text = QLabel("准备中...")
        progress_font = QFont(f['ui'], 12)
        self.progress_text.setFont(progress_font)
        self.progress_text.setStyleSheet(f"color: {c['text-secondary']};")
        self.progress_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.progress_text)
        
        return widget
        
    def _init_project(self):
        """初始化项目"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(project_name)
            logger.info(f"已创建新项目: {project_name}")
        except Exception as e:
            logger.warning(f"初始化项目失败: {e}")
            
    def _init_shortcuts(self):
        """初始化快捷键"""
        from PyQt6.QtGui import QShortcut, QKeySequence
        
        # Ctrl+Return 开始处理
        start_shortcut = QShortcut(QKeySequence("Ctrl+Return"), self)
        start_shortcut.activated.connect(self._on_start)
        
        # Esc 停止处理
        stop_shortcut = QShortcut(QKeySequence("Esc"), self)
        stop_shortcut.activated.connect(self._on_stop)
        
        # Ctrl+, 打开设置
        settings_shortcut = QShortcut(QKeySequence("Ctrl+,"), self)
        settings_shortcut.activated.connect(self._show_settings)
        
        # Ctrl+H 切换到历史
        history_shortcut = QShortcut(QKeySequence("Ctrl+H"), self)
        history_shortcut.activated.connect(lambda: self.nav.set_active_page('history'))
        
    def _on_page_changed(self, page: str):
        """页面切换"""
        if page == 'settings':
            self._show_settings()
        elif page == 'help':
            self._open_help()
        else:
            idx = {'home': 0, 'history': 1}.get(page, 0)
            self.content_stack.setCurrentIndex(idx)
            if page == 'history':
                self.history_page.refresh_history()
                
    def _show_settings(self):
        """显示设置对话框"""
        try:
            from ui.dialogs.settings_dialog import SettingsDialog
            dialog = SettingsDialog(self)
            dialog.exec()
        except Exception as e:
            logger.error(f"无法打开设置: {e}")
            
    def _open_help(self):
        """打开帮助"""
        import subprocess
        help_path = os.path.join(os.path.dirname(__file__), "..", "docs", "help.html")
        if os.path.exists(help_path):
            subprocess.run(['open', help_path])
            
    def _on_source_files(self, files: list):
        """处理原书文件"""
        self._add_files_to_project(files, DocumentType.SOURCE)
        
    def _on_target_files(self, files: list):
        """处理古籍库文件"""
        self._add_files_to_project(files, DocumentType.TARGET)
        
    def _add_files_to_project(self, files: list, doc_type: DocumentType):
        """添加文件到项目"""
        if not self.current_project:
            self.status_label.setText("错误：项目未初始化")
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
                self.status_label.setText(f"已添加 {success_count} 个{type_name}文件")
                self.status_label.setStyleSheet(f"color: {self.theme.colors['success']};")
                
        except Exception as e:
            self.status_label.setText(f"添加文件失败: {str(e)}")
            self.status_label.setStyleSheet(f"color: {self.theme.colors['error']};")
            
    def _on_start(self):
        """开始处理"""
        source_files = self.source_card.get_files()
        target_files = self.target_card.get_files()
        
        if not source_files:
            QMessageBox.warning(self, "提示", "请先添加原书 PDF 文件")
            return
        if not target_files:
            QMessageBox.warning(self, "提示", "请先添加古籍库 PDF 文件")
            return
        if self._is_processing:
            return
            
        # 确认对话框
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
        self.status_label.setStyleSheet(f"color: {self.theme.colors['primary']};")
        
        # 显示进度区
        self.progress_widget.show()
        self.progress_bar.setValue(0)
        self._reset_step_indicators()
        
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
        c = self.theme.colors
        
        stage_names = {
            "extract": "提取PDF",
            "ocr": "OCR识别",
            "index": "构建索引",
            "match": "文本匹配"
        }
        stage_name = stage_names.get(stage, stage)
        
        if total > 0:
            pct = int(current / total * 100)
            self.progress_bar.setValue(pct)
            self.progress_text.setText(f"{stage_name}: {pct}% ({current}/{total})")
        else:
            self.progress_text.setText(f"{stage_name}: {msg}")
            
        # 更新步骤指示器
        if stage in self._step_keys:
            current_idx = self._step_keys.index(stage)
            for i in range(len(self._step_keys)):
                if i < current_idx:
                    self._step_dots[i].setStyleSheet(f"color: {c['success']};")
                    self._step_labels[i].setStyleSheet(f"color: {c['success']};")
                elif i == current_idx:
                    self._step_dots[i].setStyleSheet(f"color: {c['primary']};")
                    self._step_labels[i].setStyleSheet(f"color: {c['text-primary']}; font-weight: 600;")
                    
    def _on_finished(self, success: bool, message: str, match_count: int):
        """处理完成"""
        c = self.theme.colors
        
        self._is_processing = False
        self.start_btn.show()
        self.stop_btn.hide()
        self.source_card.setEnabled(True)
        self.target_card.setEnabled(True)
        
        if success:
            self.progress_bar.setValue(100)
            self.progress_text.setText(f"✓ 处理完成！发现 {match_count} 个匹配")
            self.progress_text.setStyleSheet(f"color: {c['success']};")
            
            # 标记所有步骤完成
            for i in range(len(self._step_keys)):
                self._step_dots[i].setStyleSheet(f"color: {c['success']};")
                self._step_labels[i].setStyleSheet(f"color: {c['success']};")
                
            self.status_label.setText(f"✓ 发现 {match_count} 个匹配")
            self.status_label.setStyleSheet(f"color: {c['success']};")
            
            # 生成报告
            if match_count > 0:
                self._generate_and_open_report(match_count)
                
            # 重置项目
            QTimer.singleShot(2000, self._reset_for_next_project)
        else:
            self.progress_text.setText(f"✗ {message}")
            self.progress_text.setStyleSheet(f"color: {c['error']};")
            self.status_label.setText(f"✗ {message}")
            self.status_label.setStyleSheet(f"color: {c['error']};")
            
    def _reset_step_indicators(self):
        """重置步骤指示器"""
        c = self.theme.colors
        for dot in self._step_dots:
            dot.setStyleSheet(f"color: {c['text-muted']};")
        for label in self._step_labels:
            label.setStyleSheet(f"color: {c['text-muted']};")
            
    def _generate_and_open_report(self, match_count: int):
        """生成并打开报告"""
        try:
            from export.html_report import HTMLReportGenerator
            import subprocess
            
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
        """为下一个项目重置"""
        try:
            self.source_card.clear_files()
            self.target_card.clear_files()
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(new_project_name)
            
            self.progress_widget.hide()
            self.status_label.setText("准备就绪")
            self.status_label.setStyleSheet(f"color: {self.theme.colors['text-muted']};")
            
            logger.info(f"已创建新项目: {new_project_name}")
        except Exception as e:
            logger.error(f"重置失败: {e}")
            
    def _on_report_requested(self, project):
        """历史页面请求打开报告"""
        import subprocess
        import os
        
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
        
    def _on_project_selected(self, project):
        """历史页面选择项目"""
        reply = QMessageBox.question(
            self, "切换项目",
            f"是否切换到项目「{project.name}」？\n\n当前未保存的工作将会丢失。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.current_project = project
            self.nav.set_active_page('home')
            self.content_stack.setCurrentIndex(0)
            
            self.source_card.clear_files()
            self.target_card.clear_files()
            
            self.status_label.setText(f"已切换到项目: {project.name}")
            self.status_label.setStyleSheet(f"color: {self.theme.colors['info']};")
            
    def closeEvent(self, event):
        """关闭事件"""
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


def main():
    """测试入口"""
    app = QApplication(sys.argv)
    
    # 加载東方雅韻字体
    from ui.styles import fonts
    fonts.setup_ink_theme_fonts(app)
    
    # 应用主题
    theme = get_ink_theme()
    app.setStyleSheet(theme.get_stylesheet())
    
    window = InkMainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
