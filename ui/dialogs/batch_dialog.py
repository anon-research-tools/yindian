"""
批量处理对话框
支持多本书籍的排队处理
"""
import os
from typing import List, Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
    QFileDialog, QMessageBox, QProgressBar, QFrame, QWidget,
    QAbstractItemView, QInputDialog, QSplitter
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QColor, QBrush

from core.batch_processor import BatchProcessor, BatchItem, BatchItemStatus
from core.logging_config import get_logger
from models.project import Project, ProjectManager
from .settings_dialog import load_settings

logger = get_logger("batch_dialog")


class BatchProcessingThread(QThread):
    """批处理线程"""

    progress_updated = pyqtSignal(int, int, object)  # current_idx, total, item
    item_progress_updated = pyqtSignal(object, str, int, int, str)  # item, stage, current, total, msg
    item_completed = pyqtSignal(object)  # item
    batch_completed = pyqtSignal(list)  # all items

    def __init__(self, processor: BatchProcessor, parent=None):
        super().__init__(parent)
        self.processor = processor

    def run(self):
        """运行批处理"""
        # Set up callbacks
        self.processor.set_progress_callback(
            lambda idx, total, item: self.progress_updated.emit(idx, total, item)
        )
        self.processor.set_item_progress_callback(
            lambda item, stage, current, total, msg:
            self.item_progress_updated.emit(item, stage, current, total, msg)
        )
        self.processor.set_item_complete_callback(
            lambda item: self.item_completed.emit(item)
        )
        self.processor.set_batch_complete_callback(
            lambda items: self.batch_completed.emit(items)
        )

        # Start processing
        self.processor.start()

        # Wait for completion
        while self.processor.is_running():
            self.msleep(100)

    def cancel(self):
        """取消处理"""
        self.processor.cancel()


class BatchQueueItem(QWidget):
    """批处理队列项显示组件"""

    remove_requested = pyqtSignal(int)  # item_id

    def __init__(self, item: BatchItem, parent=None):
        super().__init__(parent)
        self.item = item
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # Project name
        self.name_label = QLabel(self.item.project.name)
        self.name_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(self.name_label, 1)

        # Status
        self.status_label = QLabel(self.item.status_text)
        layout.addWidget(self.status_label)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedWidth(100)
        layout.addWidget(self.progress_bar)

        # Remove button
        remove_btn = QPushButton("X")
        remove_btn.setFixedSize(24, 24)
        remove_btn.clicked.connect(lambda: self.remove_requested.emit(self.item.id))
        layout.addWidget(remove_btn)

    def update_status(self):
        """更新状态显示"""
        self.status_label.setText(self.item.status_text)
        self.progress_bar.setValue(int(self.item.progress))


class BatchDialog(QDialog):
    """批量处理对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("批量处理")
        self.setMinimumSize(900, 600)

        self._processor: Optional[BatchProcessor] = None
        self._thread: Optional[BatchProcessingThread] = None
        self._is_processing = False

        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title_label = QLabel("批量处理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel("添加多本书籍进行批量处理，系统将依次处理每本书的OCR和匹配任务。")
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #666;")
        layout.addWidget(desc_label)

        # Main splitter for queue and current task
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Queue section
        queue_group = QGroupBox("处理队列")
        queue_layout = QVBoxLayout(queue_group)

        # Toolbar
        toolbar = QHBoxLayout()

        add_btn = QPushButton("+ 添加书籍")
        add_btn.clicked.connect(self._on_add_book)
        toolbar.addWidget(add_btn)

        clear_btn = QPushButton("清空队列")
        clear_btn.clicked.connect(self._on_clear_queue)
        toolbar.addWidget(clear_btn)

        toolbar.addStretch()

        # Queue count
        self.queue_count_label = QLabel("队列: 0 项")
        toolbar.addWidget(self.queue_count_label)

        queue_layout.addLayout(toolbar)

        # Queue table
        self.queue_table = QTableWidget()
        self.queue_table.setColumnCount(6)
        self.queue_table.setHorizontalHeaderLabels([
            "序号", "项目名称", "状态", "进度", "匹配数", "用时"
        ])
        self.queue_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.queue_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.queue_table.setColumnWidth(0, 50)
        self.queue_table.setColumnWidth(3, 100)
        self.queue_table.setColumnWidth(4, 80)
        self.queue_table.setColumnWidth(5, 80)
        self.queue_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.queue_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.queue_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.queue_table.verticalHeader().setVisible(False)

        queue_layout.addWidget(self.queue_table)

        # Queue control buttons
        queue_control = QHBoxLayout()

        move_up_btn = QPushButton("上移")
        move_up_btn.clicked.connect(self._on_move_up)
        queue_control.addWidget(move_up_btn)

        move_down_btn = QPushButton("下移")
        move_down_btn.clicked.connect(self._on_move_down)
        queue_control.addWidget(move_down_btn)

        remove_btn = QPushButton("移除")
        remove_btn.clicked.connect(self._on_remove_selected)
        queue_control.addWidget(remove_btn)

        queue_control.addStretch()

        queue_layout.addLayout(queue_control)

        splitter.addWidget(queue_group)

        # Current task section
        current_group = QGroupBox("当前任务")
        current_layout = QVBoxLayout(current_group)

        # Current task info
        self.current_task_label = QLabel("无")
        self.current_task_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        current_layout.addWidget(self.current_task_label)

        # Current task progress
        self.current_progress_bar = QProgressBar()
        self.current_progress_bar.setRange(0, 100)
        self.current_progress_bar.setValue(0)
        current_layout.addWidget(self.current_progress_bar)

        # Current stage
        self.current_stage_label = QLabel("")
        self.current_stage_label.setStyleSheet("color: #666;")
        current_layout.addWidget(self.current_stage_label)

        splitter.addWidget(current_group)

        # Set splitter sizes
        splitter.setSizes([400, 150])

        layout.addWidget(splitter, 1)

        # Statistics section
        stats_group = QGroupBox("统计信息")
        stats_layout = QHBoxLayout(stats_group)

        self.total_label = QLabel("总计: 0")
        stats_layout.addWidget(self.total_label)

        self.completed_label = QLabel("已完成: 0")
        self.completed_label.setStyleSheet("color: #22C55E;")
        stats_layout.addWidget(self.completed_label)

        self.failed_label = QLabel("失败: 0")
        self.failed_label.setStyleSheet("color: #EF4444;")
        stats_layout.addWidget(self.failed_label)

        self.matches_label = QLabel("总匹配数: 0")
        stats_layout.addWidget(self.matches_label)

        stats_layout.addStretch()

        layout.addWidget(stats_group)

        # Buttons
        btn_layout = QHBoxLayout()

        self.start_btn = QPushButton("开始批量处理")
        self.start_btn.setMinimumHeight(40)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #3B82F6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 24px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2563EB;
            }
            QPushButton:disabled {
                background-color: #9CA3AF;
            }
        """)
        self.start_btn.clicked.connect(self._on_start)
        btn_layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton("停止")
        self.stop_btn.setMinimumHeight(40)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._on_stop)
        btn_layout.addWidget(self.stop_btn)

        btn_layout.addStretch()

        close_btn = QPushButton("关闭")
        close_btn.setMinimumHeight(40)
        close_btn.clicked.connect(self.close)
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

    def _connect_signals(self):
        """连接信号"""
        pass

    def _on_add_book(self):
        """添加书籍"""
        # Get project name
        name, ok = QInputDialog.getText(
            self, "添加书籍", "请输入项目名称:",
            text=f"批处理项目_{len(self._get_items()) + 1}"
        )

        if not ok or not name:
            return

        # Select source file
        source_file, _ = QFileDialog.getOpenFileName(
            self, "选择原书PDF",
            "", "PDF文件 (*.pdf)"
        )

        if not source_file:
            return

        # Select target files
        target_files, _ = QFileDialog.getOpenFileNames(
            self, "选择古籍PDF (可多选)",
            "", "PDF文件 (*.pdf)"
        )

        if not target_files:
            return

        # Initialize processor if needed
        if self._processor is None:
            settings = load_settings()
            self._processor = BatchProcessor(
                ocr_engine=settings.get("ocr_engine", "paddle"),
                gemini_api_key=settings.get("gemini_api_key", ""),
                ocr_workers=settings.get("ocr_workers", 4)
            )

        # Create project
        project_manager = ProjectManager()
        project = project_manager.create_project(name)

        # Add batch item
        self._processor.add_item(project, source_file, target_files)

        # Refresh table
        self._refresh_queue_table()
        self._update_statistics()

    def _on_clear_queue(self):
        """清空队列"""
        if self._is_processing:
            QMessageBox.warning(self, "警告", "处理过程中无法清空队列")
            return

        if self._processor:
            reply = QMessageBox.question(
                self, "确认", "确定要清空队列吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                try:
                    self._processor.clear()
                    self._refresh_queue_table()
                    self._update_statistics()
                except RuntimeError as e:
                    QMessageBox.warning(self, "警告", str(e))

    def _on_move_up(self):
        """上移选中项"""
        if self._is_processing or not self._processor:
            return

        row = self.queue_table.currentRow()
        if row <= 0:
            return

        items = self._processor.get_items()
        if row < len(items):
            self._processor.move_item_up(items[row].id)
            self._refresh_queue_table()
            self.queue_table.selectRow(row - 1)

    def _on_move_down(self):
        """下移选中项"""
        if self._is_processing or not self._processor:
            return

        row = self.queue_table.currentRow()
        items = self._processor.get_items()
        if row < 0 or row >= len(items) - 1:
            return

        self._processor.move_item_down(items[row].id)
        self._refresh_queue_table()
        self.queue_table.selectRow(row + 1)

    def _on_remove_selected(self):
        """移除选中项"""
        if self._is_processing or not self._processor:
            return

        row = self.queue_table.currentRow()
        items = self._processor.get_items()
        if 0 <= row < len(items):
            self._processor.remove_item(items[row].id)
            self._refresh_queue_table()
            self._update_statistics()

    def _on_start(self):
        """开始批量处理"""
        if not self._processor or not self._processor.get_items():
            QMessageBox.warning(self, "警告", "请先添加处理项目")
            return

        self._is_processing = True
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

        # Create and start thread
        self._thread = BatchProcessingThread(self._processor, self)
        self._thread.progress_updated.connect(self._on_progress_updated)
        self._thread.item_progress_updated.connect(self._on_item_progress_updated)
        self._thread.item_completed.connect(self._on_item_completed)
        self._thread.batch_completed.connect(self._on_batch_completed)
        self._thread.start()

    def _on_stop(self):
        """停止批量处理"""
        if self._thread:
            self._thread.cancel()

    def _on_progress_updated(self, current_idx: int, total: int, item: BatchItem):
        """进度更新"""
        self.current_task_label.setText(f"文档 {current_idx + 1}/{total}: {item.project.name}")
        self._refresh_queue_table()
        self._update_statistics()

    def _on_item_progress_updated(self, item: BatchItem, stage: str, current: int, total: int, msg: str):
        """单项进度更新"""
        stage_names = {
            "extract": "提取PDF",
            "ocr": "OCR识别",
            "index": "构建索引",
            "match": "文本匹配",
        }

        stage_name = stage_names.get(stage, stage)
        self.current_stage_label.setText(f"{stage_name}: {msg}")

        if total > 0:
            progress = int(current / total * 100)
            self.current_progress_bar.setValue(progress)

        # Update table row
        self._update_item_row(item)

    def _on_item_completed(self, item: BatchItem):
        """单项完成"""
        self._update_item_row(item)
        self._update_statistics()

    def _on_batch_completed(self, items: List[BatchItem]):
        """批量处理完成"""
        self._is_processing = False
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

        self.current_task_label.setText("处理完成")
        self.current_stage_label.setText("")
        self.current_progress_bar.setValue(100)

        self._refresh_queue_table()
        self._update_statistics()

        # Show completion message
        stats = self._processor.get_statistics()
        QMessageBox.information(
            self, "批量处理完成",
            f"处理完成!\n\n"
            f"总计: {stats['total']} 项\n"
            f"成功: {stats['completed']} 项\n"
            f"失败: {stats['failed']} 项\n"
            f"总匹配数: {stats['total_matches']}"
        )

    def _get_items(self) -> List[BatchItem]:
        """获取处理项"""
        if self._processor:
            return self._processor.get_items()
        return []

    def _refresh_queue_table(self):
        """刷新队列表格"""
        items = self._get_items()
        self.queue_table.setRowCount(len(items))

        for row, item in enumerate(items):
            self._set_item_row(row, item)

        self.queue_count_label.setText(f"队列: {len(items)} 项")

    def _set_item_row(self, row: int, item: BatchItem):
        """设置表格行"""
        # 序号
        self.queue_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))

        # 项目名称
        self.queue_table.setItem(row, 1, QTableWidgetItem(item.project.name))

        # 状态
        status_item = QTableWidgetItem(item.status_text)
        status_colors = {
            BatchItemStatus.PENDING: QColor("#9CA3AF"),
            BatchItemStatus.PROCESSING: QColor("#3B82F6"),
            BatchItemStatus.COMPLETED: QColor("#22C55E"),
            BatchItemStatus.FAILED: QColor("#EF4444"),
            BatchItemStatus.CANCELLED: QColor("#F59E0B"),
        }
        status_item.setForeground(QBrush(status_colors.get(item.status, QColor("#000000"))))
        self.queue_table.setItem(row, 2, status_item)

        # 进度
        progress_item = QTableWidgetItem(f"{int(item.progress)}%")
        self.queue_table.setItem(row, 3, progress_item)

        # 匹配数
        self.queue_table.setItem(row, 4, QTableWidgetItem(str(item.total_matches)))

        # 用时
        self.queue_table.setItem(row, 5, QTableWidgetItem(item.duration_text))

    def _update_item_row(self, item: BatchItem):
        """更新单个项目的行"""
        items = self._get_items()
        for row, it in enumerate(items):
            if it.id == item.id:
                self._set_item_row(row, item)
                break

    def _update_statistics(self):
        """更新统计信息"""
        if not self._processor:
            return

        stats = self._processor.get_statistics()
        self.total_label.setText(f"总计: {stats['total']}")
        self.completed_label.setText(f"已完成: {stats['completed']}")
        self.failed_label.setText(f"失败: {stats['failed']}")
        self.matches_label.setText(f"总匹配数: {stats['total_matches']}")

    def closeEvent(self, event):
        """关闭事件"""
        if self._is_processing:
            reply = QMessageBox.question(
                self, "确认",
                "批量处理正在进行中，确定要关闭吗？\n这将停止当前处理。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return

            if self._thread:
                self._thread.cancel()
                self._thread.wait(5000)

        event.accept()
