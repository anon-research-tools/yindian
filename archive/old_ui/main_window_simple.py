"""
主窗口 - 简洁版
根据 Pencil 设计「引典-簡潔版」实现
增强版：改进错误处理、用户体验和可靠性
"""
import os
import sys
import traceback
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QFileDialog, QMessageBox,
    QApplication, QSizePolicy, QMenu
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QAction

from models.project import Project, ProjectManager
from models.document import DocumentType, DocumentManager
from core.logging_config import get_logger

logger = get_logger("main_window")


class ProcessingThread(QThread):
    """处理线程 - 带完整错误处理"""
    progress_updated = pyqtSignal(str, int, int, str)
    finished = pyqtSignal(bool, str, int)  # success, message, match_count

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

            # 统计匹配数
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

        except ImportError as e:
            self.finished.emit(False, f"模块导入错误: {str(e)}\n请确保已安装所有依赖", 0)
        except PermissionError as e:
            self.finished.emit(False, f"权限错误: 无法访问文件\n{str(e)}", 0)
        except MemoryError:
            self.finished.emit(False, "内存不足，请关闭其他程序或减少文件数量", 0)
        except Exception as e:
            error_msg = f"处理出错: {str(e)}"
            # 记录详细错误到日志
            logger.error(error_msg, exc_info=True)
            self.finished.emit(False, error_msg, 0)

    def cancel(self):
        self._cancelled = True
        if self.pipeline:
            try:
                self.pipeline.cancel()
            except Exception:
                pass


class DropZone(QFrame):
    """文件拖放区域 - 增强版"""
    files_dropped = pyqtSignal(list)

    def __init__(self, icon: str, title: str, hint: str, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._files = []
        self._title = title
        self._default_hint = hint
        self._init_ui(icon, title, hint)

    def _init_ui(self, icon: str, title: str, hint: str):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)

        # 图标容器
        icon_wrap = QFrame()
        icon_wrap.setFixedSize(56, 56)
        icon_wrap.setStyleSheet("""
            QFrame {
                background-color: #FAFAFA;
                border: 1px solid #E5E5E5;
                border-radius: 12px;
            }
        """)
        icon_layout = QVBoxLayout(icon_wrap)
        icon_layout.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 28px; color: #666666; background: transparent; border: none;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(icon_label)
        layout.addWidget(icon_wrap, 0, Qt.AlignmentFlag.AlignCenter)

        # 标题
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("""
            font-size: 16px;
            font-weight: 600;
            color: #000000;
            background: transparent;
        """)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)

        # 提示文字
        self.hint_label = QLabel(hint)
        self.hint_label.setStyleSheet("""
            font-size: 12px;
            color: #999999;
            background: transparent;
        """)
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label.setWordWrap(True)
        layout.addWidget(self.hint_label)

        # 样式
        self.setFixedHeight(240)
        self._update_style(False)

    def _update_style(self, hover: bool):
        if hover:
            self.setStyleSheet("""
                DropZone {
                    background-color: #FEF2F2;
                    border: 2px dashed #DC2626;
                    border-radius: 12px;
                }
            """)
        elif self._files:
            self.setStyleSheet("""
                DropZone {
                    background-color: #F0FDF4;
                    border: 2px solid #22C55E;
                    border-radius: 12px;
                }
            """)
        else:
            self.setStyleSheet("""
                DropZone {
                    background-color: #FFFFFF;
                    border: 1px solid #E5E5E5;
                    border-radius: 12px;
                }
            """)

    def _update_hint(self):
        """更新提示文字，显示文件信息"""
        if self._files:
            count = len(self._files)
            # 显示文件名（最多显示2个）
            names = [os.path.basename(f) for f in self._files[:2]]
            if count > 2:
                names.append(f"等 {count} 个文件")
            self.hint_label.setText("已添加: " + ", ".join(names) if count <= 2 else f"已添加 {count} 个文件")
            self.hint_label.setStyleSheet("font-size: 12px; color: #22C55E; background: transparent;")
        else:
            self.hint_label.setText(self._default_hint)
            self.hint_label.setStyleSheet("font-size: 12px; color: #999999; background: transparent;")
        self._update_style(False)

    def add_files(self, files: list):
        """添加文件（去重）"""
        added = []
        for f in files:
            if f not in self._files and os.path.isfile(f):
                self._files.append(f)
                added.append(f)
        if added:
            self._update_hint()
            self.files_dropped.emit(added)

    def clear_files(self):
        """清空文件列表"""
        self._files = []
        self._update_hint()

    def get_files(self) -> list:
        """获取文件列表"""
        return self._files.copy()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._open_file_dialog()
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.pos())

    def _show_context_menu(self, pos):
        """显示右键菜单"""
        if not self._files:
            return
        menu = QMenu(self)
        clear_action = QAction("清空文件", self)
        clear_action.triggered.connect(self.clear_files)
        menu.addAction(clear_action)
        menu.exec(self.mapToGlobal(pos))

    def _open_file_dialog(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, f"选择{self._title}", "", "PDF文件 (*.pdf)"
        )
        if files:
            self.add_files(files)

    def _validate_pdf(self, path: str) -> bool:
        """验证PDF文件"""
        try:
            if not os.path.isfile(path):
                return False
            if not path.lower().endswith('.pdf'):
                return False
            # 检查文件大小（至少要有内容）
            if os.path.getsize(path) < 100:
                return False
            return True
        except Exception:
            return False

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                path = url.toLocalFile()
                if self._validate_pdf(path):
                    event.acceptProposedAction()
                    self._update_style(True)
                    return
        event.ignore()

    def dragLeaveEvent(self, event):
        self._update_style(False)

    def dropEvent(self, event: QDropEvent):
        self._update_style(False)
        files = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if self._validate_pdf(path):
                files.append(path)
        if files:
            self.add_files(files)
            event.acceptProposedAction()

    def enterEvent(self, event):
        if not self._files:
            self._update_style(True)

    def leaveEvent(self, event):
        self._update_style(False)


class MainWindow(QMainWindow):
    """主窗口 - 简洁版设计（增强版）"""

    def __init__(self):
        super().__init__()
        self.project_manager = ProjectManager()
        self.current_project: Project = None
        self._thread = None
        self._is_processing = False

        # 进度动画相关变量
        self._target_progress = 0
        self._current_progress = 0
        self._progress_timer = QTimer(self)
        self._progress_timer.timeout.connect(self._animate_progress)
        self._progress_stage = ""
        self._progress_total = 0
        self._progress_current = 0

        self._init_ui()
        self._init_project()

    def _init_ui(self):
        self.setWindowTitle("引典 - 古籍引文匹配系统")
        self.setMinimumSize(1280, 800)

        # 主容器
        central = QWidget()
        central.setStyleSheet("background-color: #FAFAFA;")
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ===== 顶部导航 =====
        nav = QFrame()
        nav.setStyleSheet("background-color: #FAFAFA;")
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(48, 16, 48, 16)

        # Logo
        logo_group = QHBoxLayout()
        logo_group.setSpacing(10)

        logo_mark = QLabel("引")
        logo_mark.setFixedSize(32, 32)
        logo_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_mark.setStyleSheet("""
            background-color: #DC2626;
            color: #FAFAFA;
            font-size: 18px;
            font-weight: bold;
            border-radius: 6px;
        """)
        logo_group.addWidget(logo_mark)

        brand_name = QLabel("引典")
        brand_name.setStyleSheet("""
            font-size: 18px;
            font-weight: 600;
            color: #000000;
            background: transparent;
        """)
        logo_group.addWidget(brand_name)
        nav_layout.addLayout(logo_group)

        nav_layout.addStretch()

        # 项目名称标签
        self.project_label = QLabel("")
        self.project_label.setStyleSheet("""
            font-size: 12px;
            color: #666666;
            background: transparent;
            padding: 8px 12px;
        """)
        nav_layout.addWidget(self.project_label)

        # 导入项目按钮
        import_project_btn = QPushButton("导入项目")
        import_project_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        import_project_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px solid #E5E5E5;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 12px;
                color: #000000;
            }
            QPushButton:hover {
                background-color: #F5F5F5;
            }
        """)
        import_project_btn.clicked.connect(self._import_project)
        nav_layout.addWidget(import_project_btn)

        # 新建项目按钮
        new_project_btn = QPushButton("+ 新建项目")
        new_project_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_project_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px solid #E5E5E5;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 12px;
                color: #000000;
            }
            QPushButton:hover {
                background-color: #F5F5F5;
            }
        """)
        new_project_btn.clicked.connect(self._create_new_project)
        nav_layout.addWidget(new_project_btn)

        # 设置按钮
        settings_btn = QPushButton("⚙ 设置")
        settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        settings_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px solid #E5E5E5;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 12px;
                color: #000000;
            }
            QPushButton:hover {
                background-color: #F5F5F5;
            }
        """)
        settings_btn.clicked.connect(self._show_settings)
        nav_layout.addWidget(settings_btn)

        main_layout.addWidget(nav)

        # ===== 主内容区 =====
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(80, 48, 80, 48)
        content_layout.setSpacing(40)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Hero 区域
        hero = QVBoxLayout()
        hero.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero.setSpacing(12)

        hero_title = QLabel("古籍引文自动匹配")
        hero_title.setStyleSheet("""
            font-size: 40px;
            font-weight: 600;
            color: #000000;
            background: transparent;
        """)
        hero_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero.addWidget(hero_title)

        hero_subtitle = QLabel("上传 PDF 文件，一键开始智能匹配分析")
        hero_subtitle.setStyleSheet("""
            font-size: 16px;
            color: #666666;
            background: transparent;
        """)
        hero_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero.addWidget(hero_subtitle)

        content_layout.addLayout(hero)

        # 上传区域
        upload_area = QHBoxLayout()
        upload_area.setSpacing(32)

        self.source_zone = DropZone("📖", "原书 PDF", "拖放文件到此处或点击上传\n右键可清空")
        self.source_zone.files_dropped.connect(self._on_source_files)
        upload_area.addWidget(self.source_zone)

        self.target_zone = DropZone("📚", "古籍库 PDF", "拖放文件到此处或点击上传\n右键可清空")
        self.target_zone.files_dropped.connect(self._on_target_files)
        upload_area.addWidget(self.target_zone)

        # 固定上传区域宽度
        upload_container = QWidget()
        upload_container.setFixedWidth(880)
        upload_container.setLayout(upload_area)
        content_layout.addWidget(upload_container, 0, Qt.AlignmentFlag.AlignCenter)

        # 操作区域
        action_area = QVBoxLayout()
        action_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_area.setSpacing(24)

        # 按钮容器
        btn_container = QHBoxLayout()
        btn_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_container.setSpacing(16)

        # 开始按钮
        self.start_btn = QPushButton("▶  开始处理")
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC2626;
                color: #FAFAFA;
                font-size: 15px;
                font-weight: 600;
                border: none;
                border-radius: 24px;
                padding: 14px 40px;
            }
            QPushButton:hover {
                background-color: #B91C1C;
            }
            QPushButton:pressed {
                background-color: #991B1B;
            }
            QPushButton:disabled {
                background-color: #CCCCCC;
            }
        """)
        self.start_btn.clicked.connect(self._on_start)
        btn_container.addWidget(self.start_btn)

        # 停止按钮（初始隐藏）
        self.stop_btn = QPushButton("■  停止")
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #6B7280;
                color: #FAFAFA;
                font-size: 15px;
                font-weight: 600;
                border: none;
                border-radius: 24px;
                padding: 14px 30px;
            }
            QPushButton:hover {
                background-color: #4B5563;
            }
        """)
        self.stop_btn.clicked.connect(self._on_stop)
        self.stop_btn.hide()
        btn_container.addWidget(self.stop_btn)

        action_area.addLayout(btn_container)

        # 状态/提示文字
        self.status_label = QLabel("支持批量上传 · 自动 OCR 识别 · 智能引文匹配")
        self.status_label.setStyleSheet("""
            font-size: 11px;
            color: #999999;
            background: transparent;
            letter-spacing: 1px;
        """)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_area.addWidget(self.status_label)

        content_layout.addLayout(action_area)
        content_layout.addStretch()

        main_layout.addWidget(content, 1)

    def _init_project(self):
        """初始化 - 总是创建新的带时间戳的项目"""
        try:
            from datetime import datetime
            # 总是创建新项目，每次启动都是新任务
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = f"项目_{timestamp}"
            self.current_project = self.project_manager.create_project(project_name)

            # 更新项目标签
            self._update_project_label()
        except Exception as e:
            # 如果项目管理出错，显示错误但不阻止启动
            logger.warning(f"初始化项目失败: {e}")
            self.status_label.setText("⚠ 项目初始化失败，请检查存储权限")
            self.status_label.setStyleSheet("font-size: 11px; color: #F59E0B; background: transparent;")

    def _on_source_files(self, files: list):
        """处理原书文件添加"""
        self._add_files_to_project(files, DocumentType.SOURCE)

    def _on_target_files(self, files: list):
        """处理古籍库文件添加"""
        self._add_files_to_project(files, DocumentType.TARGET)

    def _add_files_to_project(self, files: list, doc_type: DocumentType):
        """将文件添加到项目"""
        if not self.current_project:
            QMessageBox.warning(self, "错误", "项目未初始化，请重启软件")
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
                self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

            # 显示错误（如果有）
            if errors:
                error_msg = "\n".join(errors[:5])  # 最多显示5个错误
                if len(errors) > 5:
                    error_msg += f"\n...等 {len(errors)} 个文件添加失败"
                QMessageBox.warning(self, "部分文件添加失败", error_msg)

        except Exception as e:
            QMessageBox.critical(self, "错误", f"添加文件失败:\n{str(e)}")

    def _on_start(self):
        """开始处理"""
        # 验证文件
        source_files = self.source_zone.get_files()
        target_files = self.target_zone.get_files()

        if not source_files:
            QMessageBox.warning(self, "提示", "请先添加原书 PDF 文件")
            return
        if not target_files:
            QMessageBox.warning(self, "提示", "请先添加古籍库 PDF 文件")
            return

        if self._is_processing:
            return

        # 确认开始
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
        self.source_zone.setEnabled(False)
        self.target_zone.setEnabled(False)
        self.status_label.setText("正在初始化...")
        self.status_label.setStyleSheet("font-size: 11px; color: #DC2626; background: transparent;")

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
        stage_names = {
            "extract": "提取PDF",
            "ocr": "OCR识别",
            "index": "构建索引",
            "match": "文本匹配"
        }
        self._progress_stage = stage_names.get(stage, stage)
        self._progress_total = total
        self._progress_current = current

        if total > 0:
            # 设置目标进度，动画会平滑过渡
            self._target_progress = int(current / total * 100)

            # 启动进度动画定时器（如果还没启动）
            if not self._progress_timer.isActive():
                self._progress_timer.start(50)  # 每50ms更新一次

            # 立即更新显示（使用当前动画进度）
            self._update_progress_display()
        else:
            self.status_label.setText(f"{self._progress_stage}: {msg}")

    def _animate_progress(self):
        """平滑动画进度更新"""
        if not self._is_processing:
            self._progress_timer.stop()
            return

        # 平滑过渡到目标进度
        diff = self._target_progress - self._current_progress

        if abs(diff) < 1:
            # 已经接近目标，直接设置
            self._current_progress = self._target_progress
        elif diff > 0:
            # 增加进度，每次增加差值的 20% 或至少 0.5%
            increment = max(diff * 0.2, 0.5)
            self._current_progress = min(self._current_progress + increment, self._target_progress)
        else:
            # 阶段切换时进度可能需要降低，直接跳转
            self._current_progress = self._target_progress

        self._update_progress_display()

    def _update_progress_display(self):
        """更新进度显示"""
        pct = int(self._current_progress)
        if self._progress_total > 0:
            self.status_label.setText(
                f"{self._progress_stage}: {pct}% ({self._progress_current}/{self._progress_total})"
            )

    def _on_finished(self, success: bool, message: str, match_count: int):
        """处理完成"""
        self._is_processing = False
        self._progress_timer.stop()  # 停止进度动画
        self._current_progress = 0
        self._target_progress = 0
        self.start_btn.show()
        self.stop_btn.hide()
        self.source_zone.setEnabled(True)
        self.target_zone.setEnabled(True)

        if success:
            self.status_label.setText(f"✓ 处理完成！发现 {match_count} 个匹配")
            self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

            # 自动导出报告并显示简化的完成对话框
            self._auto_export_and_complete(match_count)
        else:
            self.status_label.setText(f"✗ {message}")
            self.status_label.setStyleSheet("font-size: 11px; color: #EF4444; background: transparent;")

            # 如果是用户取消，不显示错误对话框
            if "取消" not in message:
                QMessageBox.warning(self, "处理失败", message)

    def _show_export_dialog(self, match_count: int):
        """显示导出选项对话框（旧版，保留用于手动导出）"""
        msg = QMessageBox(self)
        msg.setWindowTitle("处理完成")
        msg.setText(f"匹配处理已完成！\n\n发现 {match_count} 个匹配结果")
        msg.setInformativeText("选择导出格式：")

        html_btn = msg.addButton("HTML 报告", QMessageBox.ButtonRole.AcceptRole)
        excel_btn = msg.addButton("Excel 报告", QMessageBox.ButtonRole.AcceptRole)
        word_btn = msg.addButton("Word 报告", QMessageBox.ButtonRole.AcceptRole)
        cancel_btn = msg.addButton("稍后导出", QMessageBox.ButtonRole.RejectRole)

        msg.exec()

        clicked = msg.clickedButton()
        if clicked == html_btn:
            self._export_report("html")
        elif clicked == excel_btn:
            self._export_report("excel")
        elif clicked == word_btn:
            self._export_report("word")

    def _auto_export_and_complete(self, match_count: int):
        """自动导出报告并显示简化的完成对话框"""
        # 获取默认导出格式
        try:
            from ui.dialogs.settings_dialog import load_settings
            settings = load_settings()
            export_format = settings.get("default_export_format", "html")
        except Exception:
            export_format = "html"

        # 自动导出报告
        output_path = self._auto_export_report(export_format)

        if output_path:
            # 自动保存缓存到项目文件夹（不询问用户）
            # 缓存已经在处理过程中自动保存到项目目录

            # 显示简化的完成对话框
            self._show_completion_dialog(match_count, output_path)
        else:
            # 导出失败，显示错误
            QMessageBox.warning(self, "导出失败", "自动导出报告失败，请稍后手动导出")

        # 重置UI准备下一个任务
        self._reset_for_new_task()

    def _auto_export_report(self, format_type: str) -> str:
        """
        自动导出报告

        Args:
            format_type: 导出格式 (html/excel/word)

        Returns:
            导出文件路径，失败返回空字符串
        """
        try:
            self.status_label.setText(f"正在导出 {format_type.upper()} 报告...")
            self.status_label.setStyleSheet("font-size: 11px; color: #DC2626; background: transparent;")
            QApplication.processEvents()

            if format_type == "html":
                from export.html_report import HTMLReportGenerator
                generator = HTMLReportGenerator(self.current_project)
            elif format_type == "excel":
                from export.excel_report import ExcelReportGenerator
                generator = ExcelReportGenerator(self.current_project)
            elif format_type == "word":
                from export.word_report import WordReportGenerator
                generator = WordReportGenerator(self.current_project)
            else:
                from export.html_report import HTMLReportGenerator
                generator = HTMLReportGenerator(self.current_project)

            output_path = generator.generate()

            self.status_label.setText(f"✓ 报告已导出")
            self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

            return output_path

        except Exception as e:
            logger.error(f"自动导出报告失败: {e}", exc_info=True)
            self.status_label.setText("✗ 导出失败")
            self.status_label.setStyleSheet("font-size: 11px; color: #EF4444; background: transparent;")
            return ""

    def _show_completion_dialog(self, match_count: int, output_path: str):
        """
        显示简化的完成对话框

        Args:
            match_count: 匹配数量
            output_path: 报告文件路径
        """
        msg = QMessageBox(self)
        msg.setWindowTitle("处理完成")
        msg.setText(f"处理完成！发现 {match_count} 个匹配\n\n报告已保存到:\n{output_path}")

        open_btn = msg.addButton("打开报告", QMessageBox.ButtonRole.AcceptRole)
        ok_btn = msg.addButton("确定", QMessageBox.ButtonRole.RejectRole)

        msg.exec()

        if msg.clickedButton() == open_btn:
            self._open_file(output_path)

    def _reset_for_new_task(self):
        """重置UI并创建新项目，准备下一个任务"""
        # 清空文件列表
        self.source_zone.clear_files()
        self.target_zone.clear_files()

        # 创建新的带时间戳的项目
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_name = f"项目_{timestamp}"

        try:
            self.current_project = self.project_manager.create_project(project_name)
            self._update_project_label()
        except Exception as e:
            logger.warning(f"创建新项目失败: {e}")

        # 重置状态
        self._reset_status()

    def _export_report(self, format_type: str = "html"):
        """导出报告"""
        try:
            self.status_label.setText(f"正在导出 {format_type.upper()} 报告...")
            self.status_label.setStyleSheet("font-size: 11px; color: #DC2626; background: transparent;")
            QApplication.processEvents()  # 更新UI

            if format_type == "html":
                from export.html_report import HTMLReportGenerator
                generator = HTMLReportGenerator(self.current_project)
            elif format_type == "excel":
                from export.excel_report import ExcelReportGenerator
                generator = ExcelReportGenerator(self.current_project)
            elif format_type == "word":
                from export.word_report import WordReportGenerator
                generator = WordReportGenerator(self.current_project)
            else:
                raise ValueError(f"未知的导出格式: {format_type}")

            output_path = generator.generate()

            self.status_label.setText(f"✓ 报告已导出")
            self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

            # 询问是否打开
            reply = QMessageBox.question(
                self, "导出成功",
                f"报告已导出到:\n{output_path}\n\n是否立即打开？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self._open_file(output_path)

            # 导出成功后，询问是否清理缓存
            self._show_cleanup_dialog()

        except Exception as e:
            self.status_label.setText("✗ 导出失败")
            self.status_label.setStyleSheet("font-size: 11px; color: #EF4444; background: transparent;")
            QMessageBox.critical(self, "导出失败", f"导出报告时出错:\n{str(e)}")

    def _open_file(self, path: str):
        """跨平台打开文件"""
        try:
            import subprocess
            if sys.platform == "darwin":  # macOS
                subprocess.run(["open", path], check=True)
            elif sys.platform == "win32":  # Windows
                os.startfile(path)
            else:  # Linux
                subprocess.run(["xdg-open", path], check=True)
        except Exception as e:
            QMessageBox.warning(self, "提示", f"无法自动打开文件，请手动打开:\n{path}")

    def _show_cleanup_dialog(self):
        """显示缓存清理对话框"""
        if not self.current_project:
            return

        from core.cache_manager import CacheManager
        cache_mgr = CacheManager(self.current_project)

        # 获取缓存大小
        total_size, sizes = cache_mgr.get_cache_size()

        if total_size < 0.1:  # 小于 0.1 MB 不提示
            return

        # 构建提示信息
        size_info = f"当前缓存占用: {total_size:.1f} MB\n"
        size_info += f"  - 图片缓存: {sizes.get('images', 0):.1f} MB\n"
        size_info += f"  - OCR缓存: {sizes.get('ocr', 0):.1f} MB\n"
        size_info += f"  - 索引缓存: {sizes.get('index', 0):.1f} MB"

        # 创建自定义对话框
        msg = QMessageBox(self)
        msg.setWindowTitle("缓存管理")
        msg.setText("报告已导出完成！\n\n是否要保存处理结果以便下次使用？")
        msg.setInformativeText(size_info)

        # 添加三个按钮
        save_btn = msg.addButton("保存结果", QMessageBox.ButtonRole.AcceptRole)
        archive_btn = msg.addButton("归档到其他位置", QMessageBox.ButtonRole.ActionRole)
        clear_btn = msg.addButton("清理缓存", QMessageBox.ButtonRole.DestructiveRole)
        msg.addButton("稍后处理", QMessageBox.ButtonRole.RejectRole)

        msg.exec()
        clicked = msg.clickedButton()

        if clicked == save_btn:
            # 保留所有缓存
            self.status_label.setText("✓ 处理结果已保存")
            self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

        elif clicked == archive_btn:
            # 归档到指定位置
            from PyQt6.QtWidgets import QFileDialog
            archive_dir = QFileDialog.getExistingDirectory(
                self, "选择归档目录",
                os.path.expanduser("~/Documents")
            )
            if archive_dir:
                try:
                    archive_path = cache_mgr.archive_results(archive_dir)
                    QMessageBox.information(
                        self, "归档成功",
                        f"处理结果已归档到:\n{archive_path}"
                    )
                    # 归档后清理缓存
                    cleared = cache_mgr.cleanup_all()
                    self.status_label.setText(f"✓ 已归档并清理 {cleared:.1f} MB 缓存")
                except Exception as e:
                    QMessageBox.warning(self, "归档失败", f"归档时出错:\n{str(e)}")

        elif clicked == clear_btn:
            # 确认清理
            confirm = QMessageBox.question(
                self, "确认清理",
                f"确定要清理 {total_size:.1f} MB 缓存吗？\n\n"
                "注意：已导出的报告不会被删除，但下次处理相同文档需要重新OCR。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if confirm == QMessageBox.StandardButton.Yes:
                cleared = cache_mgr.cleanup_all()
                self.status_label.setText(f"✓ 已清理 {cleared:.1f} MB 缓存")
                self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

    def _update_project_label(self):
        """更新项目标签显示"""
        if self.current_project:
            self.project_label.setText(f"项目: {self.current_project.name}")
        else:
            self.project_label.setText("")

    def _import_project(self):
        """导入之前的项目"""
        if self._is_processing:
            QMessageBox.warning(
                self,
                "无法导入",
                "正在处理中，请等待处理完成后再导入项目。"
            )
            return

        try:
            from ui.dialogs.project_selector_dialog import ProjectSelectorDialog
            dialog = ProjectSelectorDialog(self.project_manager, self)
            if dialog.exec():
                selected_project = dialog.get_selected_project()
                if selected_project:
                    # 切换到选中的项目
                    self.current_project = selected_project
                    self._update_project_label()

                    # 清空当前文件列表（用户需要重新添加或使用项目中已有的文件）
                    self.source_zone.clear_files()
                    self.target_zone.clear_files()

                    # 显示成功消息
                    self.status_label.setText(f"✓ 已导入项目: {selected_project.name}")
                    self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

                    # 3秒后恢复默认提示
                    QTimer.singleShot(3000, self._reset_status)

        except Exception as e:
            QMessageBox.critical(self, "导入失败", f"无法导入项目:\n{str(e)}")
            logger.error(f"导入项目失败: {e}", exc_info=True)

    def _create_new_project(self):
        """创建新项目"""
        if self._is_processing:
            QMessageBox.warning(
                self,
                "无法创建",
                "正在处理中，请等待处理完成后再创建新项目。"
            )
            return

        try:
            from ui.dialogs.new_project_dialog import NewProjectDialog
            dialog = NewProjectDialog(self)
            if dialog.exec():
                project_name = dialog.get_project_name()
                if project_name:
                    # 创建新项目
                    new_project = self.project_manager.create_project(project_name)

                    # 切换到新项目
                    self.current_project = new_project
                    self._update_project_label()

                    # 清空当前文件列表
                    self.source_zone.clear_files()
                    self.target_zone.clear_files()

                    # 显示成功消息
                    self.status_label.setText(f"✓ 已创建并切换到新项目: {project_name}")
                    self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")

                    # 3秒后恢复默认提示
                    QTimer.singleShot(3000, self._reset_status)

        except Exception as e:
            QMessageBox.critical(self, "创建失败", f"无法创建新项目:\n{str(e)}")
            logger.error(f"创建项目失败: {e}", exc_info=True)

    def _show_settings(self):
        """显示设置对话框"""
        try:
            from ui.dialogs.settings_dialog import SettingsDialog
            dialog = SettingsDialog(self)
            if dialog.exec():
                self.status_label.setText("设置已保存")
                self.status_label.setStyleSheet("font-size: 11px; color: #22C55E; background: transparent;")
                # 3秒后恢复默认提示
                QTimer.singleShot(3000, self._reset_status)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法打开设置:\n{str(e)}")

    def _reset_status(self):
        """重置状态栏"""
        if not self._is_processing:
            self.status_label.setText("支持批量上传 · 自动 OCR 识别 · 智能引文匹配")
            self.status_label.setStyleSheet("font-size: 11px; color: #999999; background: transparent;")

    def closeEvent(self, event):
        """关闭窗口事件"""
        if self._is_processing:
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
            self._thread.wait(5000)  # 等待最多5秒

        event.accept()
