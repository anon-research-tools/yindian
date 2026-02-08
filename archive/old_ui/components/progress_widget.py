"""
Progress Widget Component
Modern progress display with stats and real-time updates
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QFrame
)
from PyQt6.QtCore import pyqtSignal, Qt, QPropertyAnimation, QEasingCurve, QTimer

from .animated_button import PrimaryButton
from ui.styles.effects import apply_subtle_shadow


class StatCard(QFrame):
    """A small card showing a single statistic"""

    def __init__(self, label: str, value: str = "0", parent=None):
        super().__init__(parent)

        # 设置无障碍属性
        self.setAccessibleName(f"{label}统计卡片")
        self.setAccessibleDescription(f"显示{label}的统计数量")

        self._init_ui(label, value)

    def _init_ui(self, label: str, value: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet("""
            font-size: 24px;
            font-weight: 600;
            color: #212529;
        """)
        layout.addWidget(self.value_label)

        self.label_label = QLabel(label)
        self.label_label.setObjectName("mutedText")
        layout.addWidget(self.label_label)

        self.setStyleSheet("""
            StatCard {
                background-color: white;
                border: 1px solid #E9ECEF;
                border-radius: 8px;
            }
        """)

        # Apply subtle shadow for depth
        apply_subtle_shadow(self)

    def set_value(self, value: str):
        """Update the displayed value"""
        self.value_label.setText(value)


class ProgressWidget(QWidget):
    """A modern progress display widget"""

    start_requested = pyqtSignal()
    stop_requested = pyqtSignal()
    export_requested = pyqtSignal(str)  # format type

    def __init__(self, parent=None):
        super().__init__(parent)

        self._is_processing = False

        # Smooth progress animation
        self._real_progress = 0.0  # Real progress from worker (0-100)
        self._display_progress = 0.0  # Smoothed display progress (0-100)
        self._last_update_time = 0  # Track time since last real update

        # Progress animation timer
        self._progress_timer = QTimer()
        self._progress_timer.setInterval(150)  # Update every 150ms
        self._progress_timer.timeout.connect(self._animate_progress)

        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        # Control buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.start_btn = PrimaryButton("▶ 开始处理")
        self.start_btn.setMinimumHeight(44)
        self.start_btn.setAccessibleName("开始处理按钮")
        self.start_btn.setAccessibleDescription("开始执行文本匹配处理")
        self.start_btn.setToolTip("开始处理 (Ctrl+Return)")
        self.start_btn.setShortcut("Ctrl+Return")
        self.start_btn.clicked.connect(self._on_start)
        btn_layout.addWidget(self.start_btn, 1)

        self.stop_btn = QPushButton("■ 停止")
        self.stop_btn.setMinimumHeight(44)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setAccessibleName("停止处理按钮")
        self.stop_btn.setAccessibleDescription("停止当前正在进行的处理任务")
        self.stop_btn.setToolTip("停止处理 (Esc)")
        self.stop_btn.setShortcut("Esc")
        self.stop_btn.clicked.connect(self._on_stop)
        btn_layout.addWidget(self.stop_btn)

        layout.addLayout(btn_layout)

        # Progress section
        progress_frame = QFrame()
        progress_frame.setObjectName("card")
        progress_layout = QVBoxLayout(progress_frame)
        progress_layout.setContentsMargins(16, 16, 16, 16)
        progress_layout.setSpacing(12)

        # Status text
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("font-size: 14px; color: #6C757D;")
        progress_layout.addWidget(self.status_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setAccessibleName("处理进度条")
        self.progress_bar.setAccessibleDescription("显示当前处理任务的完成百分比")
        progress_layout.addWidget(self.progress_bar)

        # Progress details
        details_layout = QHBoxLayout()

        self.progress_text = QLabel("0%")
        self.progress_text.setStyleSheet("font-weight: 500;")
        details_layout.addWidget(self.progress_text)

        details_layout.addStretch()

        self.eta_text = QLabel("")
        self.eta_text.setObjectName("mutedText")
        self.eta_text.setStyleSheet("font-size: 12px; color: #6C757D;")
        details_layout.addWidget(self.eta_text)

        self.stage_text = QLabel("")
        self.stage_text.setObjectName("mutedText")
        details_layout.addWidget(self.stage_text)

        progress_layout.addLayout(details_layout)

        progress_frame.setStyleSheet("""
            QFrame#card {
                background-color: white;
                border: 1px solid #DEE2E6;
                border-radius: 12px;
            }
        """)

        layout.addWidget(progress_frame)

        # Stats row
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(12)

        self.matches_stat = StatCard("匹配数", "0")
        stats_layout.addWidget(self.matches_stat)

        self.high_stat = StatCard("高置信度", "0")
        stats_layout.addWidget(self.high_stat)

        self.medium_stat = StatCard("中置信度", "0")
        stats_layout.addWidget(self.medium_stat)

        layout.addLayout(stats_layout)

        # Export buttons
        export_frame = QFrame()
        export_layout = QHBoxLayout(export_frame)
        export_layout.setContentsMargins(0, 0, 0, 0)
        export_layout.setSpacing(8)

        export_label = QLabel("导出报告:")
        export_label.setObjectName("mutedText")
        export_layout.addWidget(export_label)

        html_btn = QPushButton("HTML")
        html_btn.setObjectName("secondaryButton")
        html_btn.setAccessibleName("导出HTML报告")
        html_btn.setToolTip("导出为HTML格式报告，可在浏览器中查看")
        html_btn.clicked.connect(lambda: self.export_requested.emit("html"))
        export_layout.addWidget(html_btn)

        # PDF export button
        from export.pdf_report import is_pdf_export_available
        self.pdf_btn = QPushButton("PDF")
        self.pdf_btn.setObjectName("secondaryButton")
        self.pdf_btn.setAccessibleName("导出PDF报告")
        self.pdf_btn.clicked.connect(lambda: self.export_requested.emit("pdf"))
        if not is_pdf_export_available():
            self.pdf_btn.setEnabled(False)
            self.pdf_btn.setToolTip("PDF导出不可用，请安装 weasyprint: pip install weasyprint")
        else:
            self.pdf_btn.setToolTip("导出为PDF格式报告，适合打印和分享")
        export_layout.addWidget(self.pdf_btn)

        excel_btn = QPushButton("Excel")
        excel_btn.setObjectName("secondaryButton")
        excel_btn.setAccessibleName("导出Excel报告")
        excel_btn.setToolTip("导出为Excel格式报告，可进行数据分析")
        excel_btn.clicked.connect(lambda: self.export_requested.emit("excel"))
        export_layout.addWidget(excel_btn)

        word_btn = QPushButton("Word")
        word_btn.setObjectName("secondaryButton")
        word_btn.setAccessibleName("导出Word报告")
        word_btn.setToolTip("导出为Word格式报告，可编辑和注释")
        word_btn.clicked.connect(lambda: self.export_requested.emit("word"))
        export_layout.addWidget(word_btn)

        export_layout.addStretch()

        layout.addWidget(export_frame)

    def _on_start(self):
        """Start button clicked"""
        self.start_requested.emit()

    def _on_stop(self):
        """Stop button clicked"""
        self.stop_requested.emit()

    def _animate_progress(self):
        """Animate progress bar smoothly"""
        import time

        current_time = time.time()

        # Calculate target progress
        target_progress = self._real_progress

        # If display progress is behind real progress, catch up quickly
        if self._display_progress < self._real_progress:
            # Quick catch-up: 2-5% per update
            increment = min(3.0, (self._real_progress - self._display_progress) * 0.3)
            self._display_progress = min(self._display_progress + increment, self._real_progress)
            self._last_update_time = current_time

        # If no real progress update for a while, add virtual progress (but don't exceed real)
        elif current_time - self._last_update_time > 2.0:  # 2 seconds without update
            # Slow virtual progress
            if self._real_progress < 95:
                # Below 95%, can creep forward slowly (max 0.3% per update)
                max_virtual = min(self._real_progress + 3, 95)  # Can go max 3% ahead, but cap at 95
                if self._display_progress < max_virtual:
                    self._display_progress = min(self._display_progress + 0.2, max_virtual)
            else:
                # At 95% or above, wait for real completion (no virtual progress)
                pass

        # Update UI
        display_int = int(self._display_progress)
        self.progress_bar.setValue(display_int)
        self.progress_text.setText(f"{display_int}%")

    def set_processing(self, processing: bool):
        """Set processing state"""
        self._is_processing = processing

        self.start_btn.setEnabled(not processing)
        self.stop_btn.setEnabled(processing)

        if processing:
            self.start_btn.setText("处理中...")
            # Start animation timer
            self._progress_timer.start()
        else:
            self.start_btn.setText("▶ 开始处理")
            # Stop animation timer
            self._progress_timer.stop()

    def update_progress(self, current: int, total: int, stage: str = "", message: str = ""):
        """Update progress display

        The message format can be:
        - Simple: "第X页"
        - With doc name and ETA: "[文档名] 第X/Y页 - 预计剩余: Xm Xs"
        """
        import time

        if total > 0:
            # Update real progress
            new_progress = (current / total * 100)
            self._real_progress = new_progress
            self._last_update_time = time.time()

            # If display is behind, let animation catch up
            # If this is a big jump forward, update display immediately to be closer
            if new_progress > self._display_progress + 5:
                self._display_progress = new_progress - 2  # Start just behind for smooth animation

        stage_names = {
            "extract": "提取PDF",
            "ocr": "OCR识别",
            "index": "构建索引",
            "match": "文本匹配",
        }

        stage_name = stage_names.get(stage, stage)
        if message:
            # Parse the new message format to extract ETA
            eta_text = ""
            display_message = message

            # Check for ETA in the message (format: "- 预计剩余: Xm Xs")
            if " - 预计剩余: " in message:
                parts = message.split(" - 预计剩余: ")
                display_message = parts[0]
                eta_text = f"预计剩余: {parts[1]}"

            self.status_label.setText(f"{stage_name}: {display_message}")
            self.stage_text.setText(f"{current}/{total}")
            self.eta_text.setText(eta_text)
        elif stage_name:
            self.status_label.setText(f"正在{stage_name}...")
            self.eta_text.setText("")

    def update_stats(self, total: int, high: int, medium: int, low: int = 0):
        """Update statistics display"""
        self.matches_stat.set_value(str(total))
        self.high_stat.set_value(str(high))
        self.medium_stat.set_value(str(medium))

    def set_status(self, status: str):
        """Set status message"""
        self.status_label.setText(status)

    def set_complete(self, success: bool = True):
        """Mark processing as complete"""
        self.set_processing(False)
        self.eta_text.setText("")

        if success:
            # Set both real and display to 100%
            self._real_progress = 100.0
            self._display_progress = 100.0
            self.progress_bar.setValue(100)
            self.progress_text.setText("100%")
            self.status_label.setText("处理完成")
            self.status_label.setStyleSheet("font-size: 14px; color: #22C55E;")
        else:
            self.status_label.setText("处理失败")
            self.status_label.setStyleSheet("font-size: 14px; color: #EF4444;")

    def reset(self):
        """Reset to initial state"""
        self.set_processing(False)

        # Reset progress tracking
        self._real_progress = 0.0
        self._display_progress = 0.0
        self._last_update_time = 0

        self.progress_bar.setValue(0)
        self.progress_text.setText("0%")
        self.status_label.setText("就绪")
        self.status_label.setStyleSheet("font-size: 14px; color: #6C757D;")
        self.stage_text.setText("")
        self.eta_text.setText("")
        self.update_stats(0, 0, 0)
