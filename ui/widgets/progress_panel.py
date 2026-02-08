"""
Progress panel component - 4-stage processing progress display.
"""
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.design.tokens import Tokens


class ProgressPanel(QFrame):
    """
    Processing progress panel with 4 stages:
    - Extract (PDF extraction)
    - OCR (text recognition)
    - Index (indexing)
    - Match (text matching)
    """

    # Stage definitions
    STAGES = [
        ("extract", "提取"),
        ("ocr", "识别"),
        ("index", "索引"),
        ("match", "匹配"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        self._current_stage = None
        self._stage_labels = []
        self._stage_dots = []

        self._init_ui()

    def _init_ui(self):
        """Initialize the progress panel UI."""
        c = Tokens.colors
        r = Tokens.radius
        f = Tokens.fonts

        # Panel styling
        self.setObjectName("progressPanel")
        self.setStyleSheet(f"""
            QFrame#progressPanel {{
                background-color: {c.BG_CARD_SOLID};
                border: 0.5px solid {c.BORDER};
                border-radius: {r.LG}px;
            }}
        """)
        self.setFixedWidth(480)
        self.setFixedHeight(150)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(20)

        # === Stage indicators ===
        stages_widget = QWidget()
        stages_layout = QHBoxLayout(stages_widget)
        stages_layout.setContentsMargins(0, 0, 0, 0)
        stages_layout.setSpacing(0)

        for i, (stage_key, stage_name) in enumerate(self.STAGES):
            # Add connector line between stages
            if i > 0:
                line = QFrame()
                line.setFixedHeight(1)
                line.setStyleSheet(f"background-color: {c.BORDER};")
                stages_layout.addWidget(line, 1)

            # Stage container
            stage_container = QWidget()
            stage_v = QVBoxLayout(stage_container)
            stage_v.setContentsMargins(0, 0, 0, 0)
            stage_v.setSpacing(6)
            stage_v.setAlignment(Qt.AlignmentFlag.AlignCenter)

            # Status dot
            dot = QLabel("●")
            dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
            dot_font = QFont()
            dot_font.setPointSize(8)
            dot.setFont(dot_font)
            dot.setStyleSheet(f"color: {c.TEXT_QUATERNARY};")
            self._stage_dots.append(dot)
            stage_v.addWidget(dot)

            # Stage label
            label = QLabel(stage_name)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label_font = QFont()
            label_font.setFamilies(["SF Pro Text", "PingFang SC"])
            label_font.setPointSize(12)
            label.setFont(label_font)
            label.setStyleSheet(f"color: {c.TEXT_TERTIARY};")
            self._stage_labels.append(label)
            stage_v.addWidget(label)

            stages_layout.addWidget(stage_container)

        layout.addWidget(stages_widget)

        # === Progress bar ===
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: rgba(0, 0, 0, 0.05);
                border: none;
                border-radius: 2px;
            }}
            QProgressBar::chunk {{
                background-color: {c.ACCENT};
                border-radius: 2px;
            }}
        """)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        # === Progress text ===
        self.progress_text = QLabel("准备中...")
        progress_font = QFont()
        progress_font.setFamilies(["SF Pro Text", "PingFang SC"])
        progress_font.setPointSize(f.SIZE_SM)
        progress_font.setWeight(QFont.Weight.Medium)
        self.progress_text.setFont(progress_font)
        self.progress_text.setStyleSheet(f"color: {c.TEXT_SECONDARY};")
        self.progress_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.progress_text)

    def set_stage(self, stage: str):
        """
        Set the current processing stage.

        Args:
            stage: One of 'extract', 'ocr', 'index', 'match'
        """
        c = Tokens.colors
        f = Tokens.fonts

        stage_keys = [s[0] for s in self.STAGES]

        if stage not in stage_keys:
            return

        self._current_stage = stage
        current_idx = stage_keys.index(stage)

        for i in range(len(self.STAGES)):
            if i < current_idx:
                # Completed stages
                self._stage_dots[i].setStyleSheet(f"color: {c.SUCCESS};")
                self._stage_labels[i].setStyleSheet(f"color: {c.SUCCESS};")
            elif i == current_idx:
                # Current stage
                self._stage_dots[i].setStyleSheet(f"color: {c.ACCENT};")
                self._stage_labels[i].setStyleSheet(
                    f"color: {c.TEXT_PRIMARY}; font-weight: {f.WEIGHT_MEDIUM};"
                )
            else:
                # Future stages
                self._stage_dots[i].setStyleSheet(f"color: {c.TEXT_QUATERNARY};")
                self._stage_labels[i].setStyleSheet(f"color: {c.TEXT_TERTIARY};")

    def set_progress(self, current: int, total: int, message: str = ""):
        """
        Update progress bar and text.

        Args:
            current: Current progress count
            total: Total count
            message: Progress message to display
        """
        if total > 0:
            percent = int(current / total * 100)
            self.progress_bar.setValue(percent)

            if message:
                self.progress_text.setText(message)
            else:
                self.progress_text.setText(f"{percent}% ({current}/{total})")
        else:
            if message:
                self.progress_text.setText(message)

    def set_complete(self, match_count: int = 0):
        """Mark processing as complete."""
        c = Tokens.colors

        # Mark all stages as complete
        for i in range(len(self.STAGES)):
            self._stage_dots[i].setStyleSheet(f"color: {c.SUCCESS};")
            self._stage_labels[i].setStyleSheet(f"color: {c.SUCCESS};")

        self.progress_bar.setValue(100)
        self.progress_text.setText(f"✓ 完成！发现 {match_count} 个匹配")
        self.progress_text.setStyleSheet(f"color: {c.SUCCESS};")

    def set_error(self, message: str):
        """Display error state."""
        c = Tokens.colors

        self.progress_text.setText(f"✗ {message}")
        self.progress_text.setStyleSheet(f"color: {c.ERROR};")

    def reset(self):
        """Reset to initial state."""
        c = Tokens.colors

        self._current_stage = None
        self.progress_bar.setValue(0)
        self.progress_text.setText("准备中...")
        self.progress_text.setStyleSheet(f"color: {c.TEXT_SECONDARY};")

        for i in range(len(self.STAGES)):
            self._stage_dots[i].setStyleSheet(f"color: {c.TEXT_QUATERNARY};")
            self._stage_labels[i].setStyleSheet(f"color: {c.TEXT_TERTIARY};")
