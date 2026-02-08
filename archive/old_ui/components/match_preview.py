"""
Match Preview Component
Display real-time match previews during processing
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QPushButton
)
from PyQt6.QtCore import pyqtSignal, Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QColor

from ui.styles.effects import apply_subtle_shadow


class MatchPreviewCard(QFrame):
    """A card showing a single match preview"""

    def __init__(self, match_data: dict, parent=None):
        super().__init__(parent)

        self.match_data = match_data
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        # Header with confidence badge
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        confidence = self.match_data.get('confidence', 0)

        if confidence >= 0.9:
            level = "高"
            badge_style = "background-color: #DCFCE7; color: #166534;"
            border_color = "#22C55E"
        elif confidence >= 0.6:
            level = "中"
            badge_style = "background-color: #FEF3C7; color: #92400E;"
            border_color = "#F59E0B"
        else:
            level = "低"
            badge_style = "background-color: #F3F4F6; color: #6B7280;"
            border_color = "#9CA3AF"

        badge = QLabel(level)
        badge.setStyleSheet(f"""
            {badge_style}
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        """)
        badge.setFixedWidth(24)
        header_layout.addWidget(badge)

        conf_label = QLabel(f"置信度: {confidence:.0%}")
        conf_label.setStyleSheet("color: #6C757D; font-size: 12px;")
        header_layout.addWidget(conf_label)

        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Source text
        source_doc = self.match_data.get('source_doc', '')
        source_text = self.match_data.get('source_text', '')[:40]
        if len(self.match_data.get('source_text', '')) > 40:
            source_text += "..."

        source_layout = QVBoxLayout()
        source_layout.setSpacing(2)

        source_label = QLabel(f"原书: {source_doc}")
        source_label.setStyleSheet("color: #6C757D; font-size: 11px;")
        source_layout.addWidget(source_label)

        source_content = QLabel(f'"{source_text}"')
        source_content.setStyleSheet("color: #374151; font-size: 13px;")
        source_content.setWordWrap(True)
        source_layout.addWidget(source_content)

        layout.addLayout(source_layout)

        # Target text (if available)
        target_doc = self.match_data.get('target_doc', '')
        target_text = self.match_data.get('target_text', '')[:40]
        if target_text:
            if len(self.match_data.get('target_text', '')) > 40:
                target_text += "..."

            target_layout = QVBoxLayout()
            target_layout.setSpacing(2)

            target_label = QLabel(f"古籍: {target_doc}")
            target_label.setStyleSheet("color: #6C757D; font-size: 11px;")
            target_layout.addWidget(target_label)

            target_content = QLabel(f'"{target_text}"')
            target_content.setStyleSheet("color: #374151; font-size: 13px;")
            target_content.setWordWrap(True)
            target_layout.addWidget(target_content)

            layout.addLayout(target_layout)

        # Styling with colored left border
        self.setStyleSheet(f"""
            MatchPreviewCard {{
                background-color: white;
                border: 1px solid #E9ECEF;
                border-left: 4px solid {border_color};
                border-radius: 8px;
            }}
        """)

        # Apply subtle shadow
        apply_subtle_shadow(self)


class MatchPreview(QWidget):
    """A widget showing real-time match previews"""

    MAX_ITEMS = 10

    def __init__(self, parent=None):
        super().__init__(parent)

        self._matches = []
        self._match_count = 0
        self._high_count = 0

        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Header
        header_layout = QHBoxLayout()

        title = QLabel("实时匹配预览")
        title.setObjectName("sectionTitle")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.count_label = QLabel("等待处理...")
        self.count_label.setObjectName("mutedText")
        header_layout.addWidget(self.count_label)

        layout.addLayout(header_layout)

        # Scroll area for match cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
            }
        """)

        self.cards_container = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(8)
        self.cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Empty state
        self.empty_label = QLabel("匹配结果将显示在这里")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setStyleSheet("""
            color: #ADB5BD;
            padding: 40px;
            font-size: 13px;
        """)
        self.cards_layout.addWidget(self.empty_label)

        scroll.setWidget(self.cards_container)
        layout.addWidget(scroll, 1)

    def add_match(self, match_data: dict):
        """Add a new match to the preview"""
        # Hide empty state
        self.empty_label.hide()

        # Update counts
        self._match_count += 1
        confidence = match_data.get('confidence', 0)
        if confidence >= 0.9:
            self._high_count += 1

        # Update count label
        self.count_label.setText(
            f"已发现: {self._match_count}条 | 高置信度: {self._high_count}条"
        )

        # Create and add card at the top
        card = MatchPreviewCard(match_data)
        self.cards_layout.insertWidget(0, card)

        # Remove old cards if too many
        while self.cards_layout.count() > self.MAX_ITEMS + 1:  # +1 for empty label
            item = self.cards_layout.takeAt(self.cards_layout.count() - 1)
            if item.widget() and item.widget() != self.empty_label:
                item.widget().deleteLater()

    def clear(self):
        """Clear all matches"""
        # Remove all cards
        while self.cards_layout.count() > 1:  # Keep empty label
            item = self.cards_layout.takeAt(0)
            if item.widget() and item.widget() != self.empty_label:
                item.widget().deleteLater()

        # Show empty state
        self.empty_label.show()

        # Reset counts
        self._match_count = 0
        self._high_count = 0
        self.count_label.setText("等待处理...")

    def set_complete(self, total: int, high: int):
        """Mark preview as complete"""
        self.count_label.setText(
            f"处理完成: {total}条匹配 | 高置信度: {high}条"
        )
        self.count_label.setStyleSheet("color: #22C55E; font-weight: 500;")

    def reset(self):
        """Reset to initial state"""
        self.clear()
        self.count_label.setStyleSheet("")
