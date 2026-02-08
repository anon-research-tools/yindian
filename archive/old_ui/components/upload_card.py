"""
UploadCard Component - Japanese-Swiss Design System
"""
import os
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QWidget, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import pyqtSignal, Qt, QPropertyAnimation, QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QFont, QColor

from ui.styles import fonts
from ui.styles.theme_manager import ThemeManager
from ui.styles.responsive import get_responsive_manager
from ui.strings import get_string as _


class UploadCard(QFrame):
    """UploadCard Component - Japanese-Swiss Design System"""

    files_added = pyqtSignal(list)
    file_count_changed = pyqtSignal(int)

    def __init__(
        self,
        card_type: str = "source",
        title_en: str = "SOURCE DOCUMENTS",
        title_cn: str = "原典文献",
        subtitle: str = "Original Ancient Texts • 原书",
        accent_color: str = "#DC2626",
        footer_text: str = "Powered by 引典团队",
        footer_icon: str = "✨",
        parent=None
    ):
        super().__init__(parent)
        self.card_type = card_type
        self.title_en = title_en
        self.title_cn = title_cn
        self.subtitle = subtitle
        self.accent_color = accent_color
        self.footer_text = footer_text
        self.footer_icon = footer_icon
        self.theme = ThemeManager()
        self._responsive = get_responsive_manager()
        self._file_paths = []
        self._file_count = 0
        self._is_drag_over = False
        self._is_hovered = False
        self._init_ui()
        self.setAcceptDrops(True)
        self._setup_animations()
        self.setAccessibleName(f"{title_cn}上传卡片")
        self.setAccessibleDescription(f"拖放或点击上传{title_cn}。支持PDF文件。{subtitle}")
        self._responsive.breakpoint_changed.connect(self._on_breakpoint_changed)

    def _init_ui(self):
        """Initialize the UI - 精确匹配 Pencil 设计"""
        # Pencil: card has no internal padding, sections handle their own padding
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = self._create_header()
        layout.addWidget(header)

        self.drop_zone = self._create_drop_zone()
        layout.addWidget(self.drop_zone)

        footer = self._create_footer()
        layout.addWidget(footer)

        self._apply_card_style()
        self._update_drop_zone_style()

    def _create_header(self) -> QWidget:
        """卡片头部: 彩色圆点 + 标题 | 文件计数 (Pencil: padding [16, 24])"""
        header = QFrame()
        header.setStyleSheet("border-bottom: 1px solid rgba(0, 0, 0, 0.06);")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.setSpacing(10)

        # 彩色圆点 (Pencil: 8x8 colored dot)
        dot = QFrame()
        dot.setFixedSize(8, 8)
        dot.setStyleSheet(f"""
            QFrame {{
                background-color: {self.accent_color};
                border-radius: 4px;
                border: none;
            }}
        """)
        header_layout.addWidget(dot)

        # 中文标题 (Pencil: Space Grotesk 15px 600)
        cn_title = QLabel(self.title_cn)
        cn_title.setObjectName("cardTitle")
        cn_title.setStyleSheet(f"""
            font-family: 'Space Grotesk', 'Inter Variable', sans-serif;
            font-size: 15px; font-weight: 600;
            color: {self.theme.get_color('text-primary')};
            border: none;
        """)
        header_layout.addWidget(cn_title)

        header_layout.addStretch()

        # 文件计数 (Pencil: Inter 13px, $--gray-secondary)
        self.file_count_label = QLabel(_('file_count_label', count=0))
        self.file_count_label.setStyleSheet(f"""
            font-family: 'Inter Variable', 'Inter', sans-serif;
            font-size: 13px;
            color: {self.theme.get_color('text-secondary')};
            border: none;
        """)
        self.file_count_label.setAccessibleName("文件数量")
        header_layout.addWidget(self.file_count_label)

        return header

    def _create_drop_zone(self) -> QPushButton:
        """拖放区域 (Pencil: height 200px, gap 12px, centered)"""
        drop_zone = QPushButton()
        drop_zone.setObjectName("dropZone")
        drop_zone.setCursor(Qt.CursorShape.PointingHandCursor)
        drop_zone.clicked.connect(self._open_file_dialog)
        drop_zone.setAccessibleName(f"{self.title_cn}拖放区域")
        drop_zone.setAccessibleDescription("拖放PDF文件到这里或点击选择文件")
        drop_zone.setToolTip("拖放PDF文件或点击选择 · 支持批量上传")

        drop_layout = QVBoxLayout(drop_zone)
        drop_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_layout.setSpacing(12)

        # 图标 (Pencil: Material icon 36px)
        icon_label = QLabel("📄")
        icon_label.setStyleSheet("font-size: 32px; background: transparent; border: none;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_layout.addWidget(icon_label)

        # 主提示 (Pencil: Inter 14px, $--gray-secondary)
        drop_hint_main = _('drop_hint_main')
        self.drop_text = QLabel(drop_hint_main)
        self.drop_text.setStyleSheet(f"""
            font-family: 'Inter Variable', 'Inter', sans-serif;
            font-size: 14px;
            color: {self.theme.get_color('text-secondary')};
            background: transparent; border: none;
        """)
        self.drop_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_layout.addWidget(self.drop_text)

        # 次提示 (Pencil: Inter 12px, $--gray-muted)
        drop_hint_sub = _('drop_hint_sub')
        if drop_hint_sub:
            hint_label = QLabel(drop_hint_sub)
            hint_label.setStyleSheet(f"""
                font-family: 'Inter Variable', 'Inter', sans-serif;
                font-size: 12px;
                color: {self.theme.get_color('text-muted')};
                background: transparent; border: none;
            """)
            hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            drop_layout.addWidget(hint_label)

        # 固定高度 200px (Pencil spec)
        drop_zone.setFixedHeight(200)

        return drop_zone

    def _create_footer(self) -> QWidget:
        """卡片底部: 英文标签 (Pencil: padding [12, 24], Space Grotesk 11px 500)"""
        footer = QWidget()
        footer.setStyleSheet("border-top: 1px solid rgba(0, 0, 0, 0.06);")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(24, 12, 24, 12)
        footer_layout.setSpacing(0)

        if self.footer_text:
            footer_label = QLabel(self.footer_text)
            footer_label.setStyleSheet(f"""
                font-family: 'Space Grotesk', 'Inter Variable', sans-serif;
                font-size: 11px; font-weight: 500; letter-spacing: 1px;
                color: {self.theme.get_color('text-muted')};
            """)
            footer_layout.addWidget(footer_label)
            footer_layout.addStretch()
        else:
            footer.hide()

        return footer

    def _setup_animations(self):
        self.border_anim = QVariantAnimation(self)
        self.border_anim.setDuration(200)
        self.border_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.border_anim.valueChanged.connect(self._update_border_color)

        # 無陰影 - Apple 極簡風格
        self.shadow_effect = None
        self.shadow_anim = None

    def _update_border_color(self, color: QColor):
        self.setStyleSheet(f"""
            UploadCard {{
                background-color: rgba(255, 255, 255, 0.72);
                border: 1px solid {color.name()};
                border-radius: 12px;
            }}
        """)

    def _update_shadow(self, alpha: int):
        # 使用深色阴影，更自然
        color = QColor(0, 0, 0, alpha)
        self.shadow_effect.setColor(color)
        self.shadow_effect.setBlurRadius(20 + alpha / 5)  # 悬停时阴影更大

    def _apply_card_style(self):
        c = self.theme.colors
        self.setStyleSheet(f"""
            UploadCard {{
                background-color: rgba(255, 255, 255, 0.72);
                border: 1px solid rgba(0, 0, 0, 0.06);
                border-radius: 12px;
            }}
        """)

    def _update_drop_zone_style(self):
        c = self.theme.colors
        size_css = "min-height: 200px; max-height: 200px;"
        if self._is_drag_over:
            style = f"""
                QPushButton#dropZone {{
                    background-color: {c['primary-50']};
                    border: 2px dashed {self.accent_color};
                    border-radius: 8px;
                    {size_css}
                }}
            """
        elif self._file_paths:
            style = f"""
                QPushButton#dropZone {{
                    background-color: {c['success-50']};
                    border: none;
                    border-radius: 8px;
                    {size_css}
                }}
                QPushButton#dropZone:hover {{
                    background-color: {c['success-100']};
                }}
            """
        else:
            style = f"""
                QPushButton#dropZone {{
                    background-color: rgba(250, 250, 250, 0.5);
                    border: 1px dashed rgba(0, 0, 0, 0.1);
                    border-radius: 8px;
                    {size_css}
                }}
                QPushButton#dropZone:hover {{
                    background-color: rgba(0, 0, 0, 0.03);
                }}
            """
        self.drop_zone.setStyleSheet(style)

    def _update_drop_text(self):
        c = self.theme.colors
        if self._file_paths:
            count = len(self._file_paths)
            self.drop_text.setText(_('files_added_count', count=count))
            self.drop_text.setStyleSheet(f"""
                font-family: 'Inter Variable', 'Inter', sans-serif;
                font-size: 14px;
                color: {c['success']};
                background: transparent; border: none;
            """)
        else:
            self.drop_text.setText(_('drop_hint_main'))
            self.drop_text.setStyleSheet(f"""
                font-family: 'Inter Variable', 'Inter', sans-serif;
                font-size: 14px;
                color: {c['text-secondary']};
                background: transparent; border: none;
            """)
        self._update_drop_zone_style()

    def _update_file_count_label(self):
        self.file_count_label.setText(_('file_count_label', count=self._file_count))

    def _open_file_dialog(self):
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            f"选择{self.title_cn}",
            "",
            "PDF文件 (*.pdf)"
        )
        if file_paths:
            self._add_files(file_paths)

    def _add_files(self, file_paths: list):
        added = []
        for path in file_paths:
            if path not in self._file_paths and os.path.isfile(path):
                self._file_paths.append(path)
                added.append(path)
        if added:
            self._file_count = len(self._file_paths)
            self._update_drop_text()
            self._update_file_count_label()
            self.files_added.emit(added)
            self.file_count_changed.emit(self._file_count)

    def clear_files(self):
        self._file_paths = []
        self._file_count = 0
        self._update_drop_text()
        self._update_file_count_label()
        self.file_count_changed.emit(0)

    def get_files(self) -> list:
        return self._file_paths.copy()

    def get_file_count(self) -> int:
        return self._file_count

    def enterEvent(self, event):
        if not self._is_hovered:
            self._is_hovered = True
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor(0, 0, 0, 15))
            self.border_anim.setEndValue(QColor(self.accent_color))
            self.border_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self._is_hovered and not self._is_drag_over:
            self._is_hovered = False
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor(self.accent_color))
            self.border_anim.setEndValue(QColor(0, 0, 0, 15))
            self.border_anim.start()
        super().leaveEvent(event)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                path = url.toLocalFile()
                if path.lower().endswith('.pdf'):
                    event.acceptProposedAction()
                    self._is_drag_over = True
                    self._update_drop_zone_style()
                    return
        event.ignore()

    def dragLeaveEvent(self, event):
        self._is_drag_over = False
        self._update_drop_zone_style()

    def dropEvent(self, event: QDropEvent):
        self._is_drag_over = False
        self._update_drop_zone_style()
        file_paths = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith('.pdf'):
                file_paths.append(path)
        if file_paths:
            self._add_files(file_paths)
            event.acceptProposedAction()
        else:
            event.ignore()

    def _on_breakpoint_changed(self, breakpoint: str):
        self.update_responsive_layout()

    def update_responsive_layout(self):
        # Pencil: card has zero margins, sections handle own padding
        # Drop zone fixed at 200px height - no responsive override
        pass
