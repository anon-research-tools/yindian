"""
Home view - Main upload and processing page.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from ui.design.tokens import Tokens
from ui.widgets.upload_card import UploadCard
from ui.widgets.action_button import ActionButton
from ui.widgets.progress_panel import ProgressPanel


class HomeView(QWidget):
    """
    Home page with dual upload cards and action buttons.

    Signals:
        start_requested: Emitted when start button is clicked
        stop_requested: Emitted when stop button is clicked
        source_files_added(list): Emitted when source files are added
        target_files_added(list): Emitted when target files are added
    """

    start_requested = pyqtSignal()
    stop_requested = pyqtSignal()
    source_files_added = pyqtSignal(list)
    target_files_added = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        """Initialize the home view UI."""
        c = Tokens.colors
        s = Tokens.spacing
        f = Tokens.fonts

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(s.CONTENT_PADDING, s.HEADER_TOP_PADDING, s.CONTENT_PADDING, s.LG)
        layout.setSpacing(0)

        # === Header section (centered) ===
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Main title - 楷体 42px for traditional cultural feel
        title = QLabel("引典")
        title_font = QFont()
        title_font.setFamilies(["STKaiti", "Kaiti SC", "KaiTi", "PingFang SC"])
        title_font.setPointSize(42)
        title_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {c.TEXT_PRIMARY};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)

        # Subtitle - smaller and lighter for elegant accent
        subtitle = QLabel("古籍引文智能匹配系统")
        subtitle_font = QFont()
        subtitle_font.setFamilies(["SF Pro Text", "PingFang SC"])
        subtitle_font.setPointSize(14)
        subtitle.setFont(subtitle_font)
        subtitle.setStyleSheet(f"color: {c.TEXT_TERTIARY};")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(subtitle)

        layout.addWidget(header)
        layout.addSpacing(48)  # Large spacing after header

        # === Cards section (centered, horizontal) ===
        cards_container = QWidget()
        cards_layout = QHBoxLayout(cards_container)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(s.CARD_GAP)
        cards_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Source card
        self.source_card = UploadCard(
            card_type="source",
            title="原书文献",
            accent_color=c.ACCENT
        )
        self.source_card.files_added.connect(self.source_files_added.emit)
        cards_layout.addWidget(self.source_card)

        # Target card
        self.target_card = UploadCard(
            card_type="target",
            title="古籍库",
            accent_color=c.INFO
        )
        self.target_card.files_added.connect(self.target_files_added.emit)
        cards_layout.addWidget(self.target_card)

        layout.addWidget(cards_container)
        layout.addStretch(1)  # Push remaining content down

        # === Action section (centered) ===
        action_area = QWidget()
        action_layout = QVBoxLayout(action_area)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(16)
        action_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(16)
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Start button
        self.start_btn = ActionButton("开始匹配", variant="primary")
        self.start_btn.setFixedWidth(180)
        self.start_btn.clicked.connect(self.start_requested.emit)
        btn_row.addWidget(self.start_btn)

        # Stop button (initially hidden)
        self.stop_btn = ActionButton("停止", variant="secondary")
        self.stop_btn.setFixedWidth(100)
        self.stop_btn.clicked.connect(self.stop_requested.emit)
        self.stop_btn.hide()
        btn_row.addWidget(self.stop_btn)

        action_layout.addLayout(btn_row)

        # Status label
        self.status_label = QLabel("准备就绪")
        status_font = QFont()
        status_font.setFamilies(["SF Pro Text", "PingFang SC"])
        status_font.setPointSize(f.SIZE_SM)
        status_font.setWeight(QFont.Weight.Medium)
        self.status_label.setFont(status_font)
        self.status_label.setStyleSheet(f"color: {c.TEXT_TERTIARY};")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_layout.addWidget(self.status_label)

        layout.addWidget(action_area)
        layout.addSpacing(24)

        # === Progress panel (initially hidden, centered) ===
        self.progress_panel = ProgressPanel()
        self.progress_panel.hide()
        layout.addWidget(self.progress_panel, alignment=Qt.AlignmentFlag.AlignCenter)

        # === Footer ===
        footer = QWidget()
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(0, 0, 0, 0)

        footer_text = QLabel("自动OCR识别 · 智能文本匹配")
        footer_font = QFont()
        footer_font.setFamilies(["SF Pro Text", "PingFang SC"])
        footer_font.setPointSize(12)
        footer_text.setFont(footer_font)
        footer_text.setStyleSheet(f"color: {c.TEXT_QUATERNARY};")
        footer_layout.addWidget(footer_text)

        footer_layout.addStretch()

        version = QLabel("v2.0")
        version_font = QFont()
        version_font.setFamilies(["SF Pro Text"])
        version_font.setPointSize(12)
        version.setFont(version_font)
        version.setStyleSheet(f"color: {c.TEXT_QUATERNARY};")
        footer_layout.addWidget(version)

        layout.addWidget(footer)

    # === Public methods ===

    def set_processing_state(self, processing: bool):
        """Update UI for processing/idle state."""
        if processing:
            self.start_btn.hide()
            self.stop_btn.show()
            self.source_card.setEnabled(False)
            self.target_card.setEnabled(False)
            self.progress_panel.show()
            self.progress_panel.reset()
        else:
            self.start_btn.show()
            self.stop_btn.hide()
            self.source_card.setEnabled(True)
            self.target_card.setEnabled(True)

    def set_status(self, message: str, status_type: str = "normal"):
        """
        Update status label.

        Args:
            message: Status message
            status_type: One of 'normal', 'success', 'error', 'accent'
        """
        c = Tokens.colors

        color_map = {
            'normal': c.TEXT_TERTIARY,
            'success': c.SUCCESS,
            'error': c.ERROR,
            'accent': c.ACCENT,
            'info': c.INFO,
        }
        color = color_map.get(status_type, c.TEXT_TERTIARY)
        self.status_label.setText(message)
        self.status_label.setStyleSheet(f"color: {color};")

    def update_progress(self, stage: str, current: int, total: int, message: str):
        """Update progress panel."""
        self.progress_panel.set_stage(stage)
        self.progress_panel.set_progress(current, total, message)

    def set_complete(self, match_count: int):
        """Mark processing as complete."""
        c = Tokens.colors

        self.progress_panel.set_complete(match_count)
        self.set_status(f"✓ 发现 {match_count} 个匹配", "success")

    def set_error(self, message: str):
        """Display error state."""
        self.progress_panel.set_error(message)
        self.set_status(f"✗ {message}", "error")

    def reset_for_new_project(self):
        """Reset UI for new project."""
        self.source_card.clear_files()
        self.target_card.clear_files()
        self.progress_panel.hide()
        self.set_status("准备就绪", "normal")

    def get_source_files(self) -> list:
        """Get source file paths."""
        return self.source_card.get_files()

    def get_target_files(self) -> list:
        """Get target file paths."""
        return self.target_card.get_files()
