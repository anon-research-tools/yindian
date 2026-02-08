"""
File Drop Zone Component
A drag-and-drop area for adding PDF files
"""
import os
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QWidget, QScrollArea, QMenu
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QAction, QMouseEvent

from models.document import Document, DocumentType
from ui.styles.effects import apply_card_shadow


class FileItem(QFrame):
    """A single file item in the drop zone"""

    remove_clicked = pyqtSignal(int)  # doc_id

    def __init__(self, doc: Document, parent=None):
        super().__init__(parent)

        self.doc = doc
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        # File icon based on status
        status_icons = {
            "pending": "📄",
            "extracting": "⏳",
            "ocr_running": "🔍",
            "completed": "✅",
            "error": "❌",
        }
        icon = status_icons.get(self.doc.status.value, "📄")

        icon_label = QLabel(icon)
        icon_label.setFixedWidth(24)
        layout.addWidget(icon_label)

        # File info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        name_label = QLabel(self.doc.display_name)
        name_label.setStyleSheet("font-weight: 500;")
        info_layout.addWidget(name_label)

        # Page count if available
        details = []
        if self.doc.page_count > 0:
            details.append(f"{self.doc.page_count}页")
        details.append(self.doc.status.value)

        details_label = QLabel(" · ".join(details))
        details_label.setStyleSheet("color: #6C757D; font-size: 12px;")
        info_layout.addWidget(details_label)

        layout.addLayout(info_layout, 1)

        # Remove button
        remove_btn = QPushButton("×")
        remove_btn.setFixedSize(28, 28)
        remove_btn.setToolTip("移除文件")
        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                font-size: 18px;
                color: #6C757D;
            }
            QPushButton:hover {
                color: #DC3545;
            }
        """)
        remove_btn.clicked.connect(lambda: self.remove_clicked.emit(self.doc.id))
        layout.addWidget(remove_btn)

        # Styling
        self.setStyleSheet("""
            FileItem {
                background-color: #F8F9FA;
                border: 1px solid #E9ECEF;
                border-radius: 8px;
            }
            FileItem:hover {
                border-color: #DEE2E6;
                background-color: #FFFFFF;
            }
        """)


class ClickableDropZone(QPushButton):
    """A clickable drop zone area - using QPushButton for reliable click handling"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        # Make button flat and style it like a frame
        self.setFlat(True)
        # Important: Ensure mouse tracking for proper event handling
        self.setMouseTracking(True)


class FileDropZone(QFrame):
    """A drop zone for PDF files with file list"""

    files_added = pyqtSignal(list)  # list of file paths
    file_removed = pyqtSignal(int)  # doc_id

    def __init__(self, title: str, doc_type: DocumentType, parent=None):
        super().__init__(parent)

        self.title = title
        self.doc_type = doc_type
        self._documents = []
        self._is_drag_over = False

        self._init_ui()
        self.setAcceptDrops(True)

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header with title
        header = QFrame()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 12, 16, 12)

        title_label = QLabel(self.title)
        title_label.setStyleSheet("font-weight: 600; font-size: 14px;")
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        # File count badge
        self.count_label = QLabel("0 个文件")
        self.count_label.setStyleSheet("color: #6C757D; font-size: 12px;")
        header_layout.addWidget(self.count_label)

        layout.addWidget(header)

        # Content area
        self.content_area = QWidget()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(16, 8, 16, 16)
        self.content_layout.setSpacing(8)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Empty state / drop zone - use clickable frame
        self.empty_state = ClickableDropZone()
        self.empty_state.clicked.connect(self._open_file_dialog)
        empty_layout = QVBoxLayout(self.empty_state)
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.setSpacing(8)

        drop_icon = QLabel("📁")
        drop_icon.setStyleSheet("font-size: 32px;")
        drop_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(drop_icon)

        drop_text = QLabel("拖放PDF到这里")
        drop_text.setStyleSheet("color: #6C757D; font-size: 14px;")
        drop_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(drop_text)

        drop_hint = QLabel("或点击选择文件")
        drop_hint.setStyleSheet("color: #ADB5BD; font-size: 12px;")
        drop_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(drop_hint)

        self.empty_state.setMinimumHeight(120)
        self.empty_state.setStyleSheet("""
            QPushButton {
                background-color: #F8F9FA;
                border: 2px dashed #DEE2E6;
                border-radius: 8px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #FEF2F2;
                border-color: #DC2626;
            }
            QPushButton:pressed {
                background-color: #FEE2E2;
            }
        """)
        self.content_layout.addWidget(self.empty_state)

        # File list container
        self.file_list_container = QWidget()
        self.file_list_layout = QVBoxLayout(self.file_list_container)
        self.file_list_layout.setContentsMargins(0, 0, 0, 0)
        self.file_list_layout.setSpacing(8)
        self.file_list_container.hide()
        self.content_layout.addWidget(self.file_list_container)

        # Add more button (hidden initially)
        self.add_more_btn = QPushButton("+ 添加更多文件")
        self.add_more_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px dashed #DEE2E6;
                border-radius: 6px;
                padding: 10px;
                color: #6C757D;
            }
            QPushButton:hover {
                background-color: #FEF2F2;
                border-color: #DC2626;
                color: #DC2626;
            }
        """)
        self.add_more_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_more_btn.clicked.connect(self._open_file_dialog)
        self.add_more_btn.hide()
        self.content_layout.addWidget(self.add_more_btn)

        layout.addWidget(self.content_area)

        # Main styling
        self.setStyleSheet("""
            FileDropZone {
                background-color: white;
                border: 1px solid #DEE2E6;
                border-radius: 12px;
            }
        """)

        # Apply shadow effect for visual depth
        apply_card_shadow(self)

    def set_documents(self, docs: list):
        """Set the list of documents"""
        self._documents = docs

        # Clear existing file items
        while self.file_list_layout.count():
            item = self.file_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Update UI based on document count
        if docs:
            self.empty_state.hide()
            self.file_list_container.show()
            self.add_more_btn.show()

            for doc in docs:
                file_item = FileItem(doc)
                file_item.remove_clicked.connect(self.file_removed.emit)
                self.file_list_layout.addWidget(file_item)

            self.count_label.setText(f"{len(docs)} 个文件")
        else:
            self.empty_state.show()
            self.file_list_container.hide()
            self.add_more_btn.hide()
            self.count_label.setText("0 个文件")

    def _open_file_dialog(self):
        """Open file dialog to select PDF files"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            f"选择{self.title}",
            "",
            "PDF文件 (*.pdf)"
        )

        if file_paths:
            self.files_added.emit(file_paths)

    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter"""
        if event.mimeData().hasUrls():
            # Check if any files are PDFs
            for url in event.mimeData().urls():
                if url.toLocalFile().lower().endswith('.pdf'):
                    event.acceptProposedAction()
                    self._set_drag_over(True)
                    return
        event.ignore()

    def dragLeaveEvent(self, event):
        """Handle drag leave"""
        self._set_drag_over(False)

    def dropEvent(self, event: QDropEvent):
        """Handle drop"""
        self._set_drag_over(False)

        urls = event.mimeData().urls()
        file_paths = []

        for url in urls:
            path = url.toLocalFile()
            if path.lower().endswith('.pdf'):
                file_paths.append(path)

        if file_paths:
            self.files_added.emit(file_paths)
            event.acceptProposedAction()
        else:
            event.ignore()

    def _set_drag_over(self, is_over: bool):
        """Set drag over state with visual feedback"""
        self._is_drag_over = is_over

        if is_over:
            self.setStyleSheet("""
                FileDropZone {
                    background-color: #FEF2F2;
                    border: 2px dashed #DC2626;
                    border-radius: 12px;
                }
            """)
        else:
            self.setStyleSheet("""
                FileDropZone {
                    background-color: white;
                    border: 1px solid #DEE2E6;
                    border-radius: 12px;
                }
            """)

    def clear_files(self):
        """Clear all files from the drop zone"""
        self.set_documents([])
