"""
Upload card component - Drag-and-drop file upload with file list.
"""
import os
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QWidget, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import pyqtSignal, Qt, QSize
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QFont, QCursor

from ui.design.tokens import Tokens
from ui.design.icons import Icons


class UploadCard(QFrame):
    """
    Upload card with drag-and-drop support.

    Signals:
        files_added(list): Emitted when files are added (list of paths)
        file_count_changed(int): Emitted when file count changes
    """

    files_added = pyqtSignal(list)
    file_count_changed = pyqtSignal(int)

    # Fixed width as per design spec
    CARD_WIDTH = 380

    def __init__(
        self,
        card_type: str = "source",
        title: str = "原书文献",
        subtitle: str = "",
        accent_color: str = None,
        parent=None
    ):
        super().__init__(parent)

        self.card_type = card_type
        self.title = title
        self.subtitle = subtitle
        self.accent_color = accent_color or Tokens.colors.ACCENT

        self._file_paths = []
        self._file_count = 0
        self._is_drag_over = False

        self._init_ui()
        self.setAcceptDrops(True)

    def _init_ui(self):
        """Initialize the card UI."""
        c = Tokens.colors
        s = Tokens.spacing
        r = Tokens.radius
        f = Tokens.fonts

        # Card styling
        self.setObjectName("uploadCard")
        self.setFixedWidth(self.CARD_WIDTH)
        self.setMinimumHeight(320)
        self._update_card_style()

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(s.CARD_PADDING, s.CARD_PADDING, s.CARD_PADDING, s.CARD_PADDING)
        layout.setSpacing(20)

        # === Header ===
        header = self._create_header()
        layout.addWidget(header)

        # === Drop zone (initially visible) ===
        self.drop_zone = self._create_drop_zone()
        layout.addWidget(self.drop_zone, 1)

        # === File list (initially hidden) ===
        self.file_list_widget = self._create_file_list()
        self.file_list_widget.hide()
        layout.addWidget(self.file_list_widget, 1)

    def _create_header(self) -> QWidget:
        """Create the header with title and file count."""
        c = Tokens.colors
        f = Tokens.fonts

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(12)

        # Color dot
        dot = QLabel()
        dot.setFixedSize(12, 12)
        dot.setStyleSheet(f"""
            background-color: {self.accent_color};
            border-radius: 6px;
        """)
        header_layout.addWidget(dot, alignment=Qt.AlignmentFlag.AlignVCenter)

        # Title group
        title_group = QWidget()
        title_layout = QVBoxLayout(title_group)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)

        # Main title
        title_label = QLabel(self.title)
        title_font = QFont()
        title_font.setFamilies(["SF Pro Text", "PingFang SC"])
        title_font.setPointSize(f.SIZE_LG)
        title_font.setWeight(QFont.Weight.DemiBold)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {c.TEXT_PRIMARY}; background: transparent;")
        title_layout.addWidget(title_label)

        # Subtitle (only if provided)
        if self.subtitle:
            subtitle_label = QLabel(self.subtitle)
            subtitle_font = QFont()
            subtitle_font.setFamilies(["SF Pro Text", "PingFang SC"])
            subtitle_font.setPointSize(f.SIZE_SM)
            subtitle_label.setFont(subtitle_font)
            subtitle_label.setStyleSheet(f"color: {c.TEXT_SECONDARY}; background: transparent;")
            title_layout.addWidget(subtitle_label)

        header_layout.addWidget(title_group, 1)

        # File count badge
        self.count_badge = QLabel("0")
        self.count_badge.setFixedSize(36, 36)
        self.count_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        count_font = QFont()
        count_font.setFamilies(["SF Pro Text"])
        count_font.setPointSize(14)
        count_font.setWeight(QFont.Weight.DemiBold)
        self.count_badge.setFont(count_font)
        self._update_count_badge()
        header_layout.addWidget(self.count_badge, alignment=Qt.AlignmentFlag.AlignVCenter)

        return header

    def _create_drop_zone(self) -> QPushButton:
        """Create the drag-and-drop zone."""
        c = Tokens.colors
        f = Tokens.fonts
        r = Tokens.radius

        drop_btn = QPushButton()
        drop_btn.setObjectName("dropZone")
        drop_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        drop_btn.clicked.connect(self._open_file_dialog)
        drop_btn.setMinimumHeight(180)

        layout = QVBoxLayout(drop_btn)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # Download/upload icon
        icon_label = QLabel()
        icon_pixmap = Icons.pixmap("arrow-down", color=c.TEXT_QUATERNARY, size=40)
        if icon_pixmap:
            icon_label.setPixmap(icon_pixmap)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("background: transparent;")
        layout.addWidget(icon_label)

        # Main hint - simplified text
        self.hint_label = QLabel("拖放 PDF 到此处")
        hint_font = QFont()
        hint_font.setFamilies(["SF Pro Text", "PingFang SC"])
        hint_font.setPointSize(15)
        hint_font.setWeight(QFont.Weight.Medium)
        self.hint_label.setFont(hint_font)
        self.hint_label.setStyleSheet(f"color: {c.TEXT_TERTIARY}; background: transparent;")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.hint_label)

        # Set initial style directly (can't call _update_drop_zone_style yet)
        drop_btn.setStyleSheet(f"""
            QPushButton#dropZone {{
                background-color: {c.BG_SECONDARY};
                border: 1.5px dashed {c.BORDER};
                border-radius: {r.BASE}px;
            }}
            QPushButton#dropZone:hover {{
                background-color: rgba(0, 0, 0, 0.02);
                border-color: {c.BORDER_HOVER};
            }}
        """)

        return drop_btn

    def _create_file_list(self) -> QWidget:
        """Create the file list container."""
        c = Tokens.colors
        r = Tokens.radius

        widget = QWidget()
        widget.setMinimumHeight(180)  # Ensure enough space for file list and clear button
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {c.ACCENT_LIGHT};
                border-radius: {r.BASE}px;
            }}
        """)

        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # Scrollable file list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { background: transparent; }")

        self.file_list_container = QWidget()
        self.file_list_container.setStyleSheet("background: transparent;")
        self.file_list_layout = QVBoxLayout(self.file_list_container)
        self.file_list_layout.setContentsMargins(0, 0, 0, 0)
        self.file_list_layout.setSpacing(6)
        self.file_list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.file_list_container)
        layout.addWidget(scroll, 1)

        # Action buttons - wrapped in container to prevent vertical compression
        action_container = QWidget()
        action_container.setFixedHeight(40)
        action_container.setStyleSheet("background: transparent;")
        action_layout = QHBoxLayout(action_container)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(24)
        action_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Add more button
        add_btn = QPushButton("添加")
        add_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        add_btn.setMinimumSize(60, 32)
        add_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        add_font = QFont()
        add_font.setFamilies(["SF Pro Text", "PingFang SC"])
        add_font.setPointSize(12)
        add_btn.setFont(add_font)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {self.accent_color};
                padding: 4px 12px;
            }}
            QPushButton:hover {{
                color: {c.TEXT_PRIMARY};
            }}
        """)
        add_btn.clicked.connect(self._open_file_dialog)
        action_layout.addWidget(add_btn)

        # Clear all button
        clear_btn = QPushButton("清除全部")
        clear_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        clear_btn.setMinimumSize(80, 32)
        clear_btn.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        clear_font = QFont()
        clear_font.setFamilies(["SF Pro Text", "PingFang SC"])
        clear_font.setPointSize(12)
        clear_btn.setFont(clear_font)
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {c.TEXT_TERTIARY};
                padding: 4px 12px;
            }}
            QPushButton:hover {{
                color: {c.ACCENT};
            }}
        """)
        clear_btn.clicked.connect(self.clear_files)
        action_layout.addWidget(clear_btn)

        layout.addWidget(action_container)

        return widget

    def _create_file_item(self, filepath: str) -> QWidget:
        """Create a single file list item."""
        c = Tokens.colors
        f = Tokens.fonts
        r = Tokens.radius

        item = QWidget()
        item.setFixedHeight(36)
        item.setStyleSheet(f"""
            QWidget {{
                background-color: {c.BG_CARD_SOLID};
                border-radius: {r.SM}px;
            }}
        """)

        layout = QHBoxLayout(item)
        layout.setContentsMargins(10, 0, 6, 0)
        layout.setSpacing(8)

        # File icon
        file_icon = QLabel()
        icon_pixmap = Icons.pixmap("file-text", color=self.accent_color, size=16)
        if icon_pixmap:
            file_icon.setPixmap(icon_pixmap)
        file_icon.setStyleSheet("background: transparent;")
        layout.addWidget(file_icon)

        # Filename
        filename = os.path.basename(filepath)
        if len(filename) > 28:
            filename = filename[:25] + "..."
        name_label = QLabel(filename)
        name_font = QFont()
        name_font.setFamilies(["SF Pro Text", "PingFang SC"])
        name_font.setPointSize(13)
        name_label.setFont(name_font)
        name_label.setStyleSheet(f"color: {c.TEXT_PRIMARY}; background: transparent;")
        name_label.setToolTip(filepath)
        layout.addWidget(name_label, 1)

        # Remove button
        remove_btn = QPushButton()
        remove_btn.setFixedSize(24, 24)
        remove_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        remove_icon = Icons.get("x", color=c.TEXT_TERTIARY, size=14)
        remove_btn.setIcon(remove_icon)
        remove_btn.setIconSize(QSize(14, 14))
        remove_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                padding: 0;
            }}
            QPushButton:hover {{
                background-color: rgba(0, 0, 0, 0.05);
                border-radius: 4px;
            }}
        """)
        remove_btn.clicked.connect(lambda: self._remove_file(filepath))
        layout.addWidget(remove_btn)

        return item

    def _update_card_style(self, hovered: bool = False):
        """Update the card border style."""
        c = Tokens.colors
        r = Tokens.radius

        if hovered:
            border_color = c.BORDER_ACCENT
        else:
            border_color = c.BORDER

        self.setStyleSheet(f"""
            UploadCard {{
                background-color: {c.BG_CARD};
                border: 0.5px solid {border_color};
                border-radius: {r.XL}px;
            }}
        """)

    def _update_drop_zone_style(self):
        """Update drop zone appearance based on state."""
        c = Tokens.colors
        r = Tokens.radius

        if self._is_drag_over:
            style = f"""
                QPushButton#dropZone {{
                    background-color: {c.ACCENT_LIGHT};
                    border: 1.5px dashed {self.accent_color};
                    border-radius: {r.BASE}px;
                }}
            """
        elif self._file_count > 0:
            style = f"""
                QPushButton#dropZone {{
                    background-color: {c.SUCCESS_LIGHT};
                    border: 1.5px solid {c.SUCCESS};
                    border-radius: {r.BASE}px;
                }}
            """
        else:
            style = f"""
                QPushButton#dropZone {{
                    background-color: {c.BG_SECONDARY};
                    border: 1.5px dashed {c.BORDER};
                    border-radius: {r.BASE}px;
                }}
                QPushButton#dropZone:hover {{
                    background-color: rgba(0, 0, 0, 0.02);
                    border-color: {c.BORDER_HOVER};
                }}
            """

        self.drop_zone.setStyleSheet(style)

    def _update_count_badge(self):
        """Update the file count badge."""
        c = Tokens.colors

        if self._file_count > 0:
            self.count_badge.setText(str(self._file_count))
            self.count_badge.setStyleSheet(f"""
                QLabel {{
                    color: {c.TEXT_ON_ACCENT};
                    background-color: {self.accent_color};
                    border-radius: 18px;
                }}
            """)
        else:
            self.count_badge.setText("0")
            self.count_badge.setStyleSheet(f"""
                QLabel {{
                    color: {c.TEXT_TERTIARY};
                    background-color: {c.BG_SECONDARY};
                    border-radius: 18px;
                }}
            """)

    def _update_file_list(self):
        """Update the file list display."""
        # Clear existing items
        while self.file_list_layout.count():
            item = self.file_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add file items
        for filepath in self._file_paths:
            file_item = self._create_file_item(filepath)
            self.file_list_layout.addWidget(file_item)

        # Toggle visibility
        if self._file_count > 0:
            self.drop_zone.hide()
            self.file_list_widget.show()
        else:
            self.drop_zone.show()
            self.file_list_widget.hide()

        self._update_count_badge()
        self._update_drop_zone_style()

    def _open_file_dialog(self):
        """Open file selection dialog."""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            f"选择{self.title}",
            "",
            "PDF文件 (*.pdf)"
        )
        if file_paths:
            self._add_files(file_paths)

    def _add_files(self, file_paths: list):
        """Add files to the list."""
        added = []
        for path in file_paths:
            if path not in self._file_paths and os.path.isfile(path):
                self._file_paths.append(path)
                added.append(path)

        if added:
            self._file_count = len(self._file_paths)
            self._update_file_list()
            self.files_added.emit(added)
            self.file_count_changed.emit(self._file_count)

    def _remove_file(self, filepath: str):
        """Remove a file from the list."""
        if filepath in self._file_paths:
            self._file_paths.remove(filepath)
            self._file_count = len(self._file_paths)
            self._update_file_list()
            self.file_count_changed.emit(self._file_count)

    def clear_files(self):
        """Clear all files."""
        self._file_paths = []
        self._file_count = 0
        self._update_file_list()
        self.file_count_changed.emit(0)

    def get_files(self) -> list:
        """Get list of file paths."""
        return self._file_paths.copy()

    def get_file_count(self) -> int:
        """Get file count."""
        return self._file_count

    # === Event handlers ===

    def enterEvent(self, event):
        """Mouse enter event."""
        self._update_card_style(hovered=True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Mouse leave event."""
        if not self._is_drag_over:
            self._update_card_style(hovered=False)
        super().leaveEvent(event)

    def dragEnterEvent(self, event: QDragEnterEvent):
        """Drag enter event."""
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                path = url.toLocalFile()
                if path.lower().endswith('.pdf'):
                    event.acceptProposedAction()
                    self._is_drag_over = True
                    self._update_drop_zone_style()
                    self.hint_label.setText("释放以上传文件")
                    return
        event.ignore()

    def dragLeaveEvent(self, event):
        """Drag leave event."""
        self._is_drag_over = False
        self._update_drop_zone_style()
        self.hint_label.setText("拖放 PDF 到此处")

    def dropEvent(self, event: QDropEvent):
        """Drop event."""
        self._is_drag_over = False
        self._update_drop_zone_style()
        self.hint_label.setText("拖放 PDF 到此处")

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
