"""
Apple Upload Card - 精致版上传卡片

设计特点：
- 420px 标准宽度
- 20px 大圆角
- 细腻阴影层次
- 完美的 4px 网格对齐
- 精致的文件列表
"""
import os
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QWidget
)
from PyQt6.QtCore import pyqtSignal, Qt, QEasingCurve, QVariantAnimation
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QFont, QColor

from ui.styles.apple_theme import get_apple_theme


class AppleUploadCard(QFrame):
    """
    Apple 风格上传卡片 - 精致版
    
    尺寸：420px 标准宽度
    圆角：20px
    内边距：32px
    """
    
    files_added = pyqtSignal(list)
    file_count_changed = pyqtSignal(int)
    
    def __init__(
        self,
        card_type: str = "source",
        title: str = "原书文献",
        subtitle: str = "待比对的古籍原文",
        accent_color: str = None,
        parent=None
    ):
        super().__init__(parent)
        self.card_type = card_type
        self.title = title
        self.subtitle = subtitle
        self.theme = get_apple_theme()
        self.accent_color = accent_color or self.theme.ACCENT
        
        self._file_paths = []
        self._file_count = 0
        self._is_drag_over = False
        self._is_hovered = False
        
        self._init_ui()
        self.setAcceptDrops(True)
        self._setup_animations()
        
    def _init_ui(self):
        """初始化UI - 精致版"""
        c = self.theme.colors
        t = self.theme
        
        # 卡片整体样式 - 0.5px 边框更细腻
        self.setObjectName("appleCard")
        self.setStyleSheet(f"""
            AppleUploadCard {{
                background-color: {c['bg-primary']};
                border-radius: 20px;
                border: 0.5px solid {c['border']};
            }}
        """)
        
        # 设置固定宽度，保持比例
        self.setMinimumWidth(400)
        self.setMaximumWidth(460)
        
        # 主布局 - 32px 内边距
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # === 头部区域 ===
        header = self._create_header()
        layout.addWidget(header)
        
        # === 拖放区域 ===
        self.drop_zone = self._create_drop_zone()
        layout.addWidget(self.drop_zone, 1, Qt.AlignmentFlag.AlignTop)
        
        # === 文件列表（初始隐藏）===
        self.file_list_widget = self._create_file_list()
        self.file_list_widget.hide()
        layout.addWidget(self.file_list_widget)
        
        # 应用拖放区域样式
        self._update_drop_zone_style()
        
    def _create_header(self) -> QWidget:
        """创建头部 - 精致对齐"""
        c = self.theme.colors
        t = self.theme
        
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(16)
        
        # 左侧：色点 + 标题
        left = QWidget()
        left_layout = QHBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)
        
        # 色点 - 12px
        dot = QLabel()
        dot.setFixedSize(12, 12)
        dot.setStyleSheet(f"""
            background-color: {self.accent_color};
            border-radius: 6px;
        """)
        left_layout.addWidget(dot, alignment=Qt.AlignmentFlag.AlignVCenter)
        
        # 标题组
        title_group = QWidget()
        title_layout = QVBoxLayout(title_group)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(4)
        
        # 主标题 - 20px, Semibold
        title_label = QLabel(self.title)
        title_font = QFont(t.FONT_FAMILY, t.FONT_SIZE_TITLE_3)
        title_font.setWeight(t.WEIGHT_SEMIBOLD)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {c['text-primary']}; background: transparent;")
        title_layout.addWidget(title_label)
        
        # 副标题 - 14px, Regular, 次要色
        subtitle_label = QLabel(self.subtitle)
        subtitle_font = QFont(t.FONT_FAMILY, t.FONT_SIZE_SUBHEAD)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet(f"color: {c['text-secondary']}; background: transparent;")
        title_layout.addWidget(subtitle_label)
        
        left_layout.addWidget(title_group)
        header_layout.addWidget(left, 1)
        
        # 右侧：文件计数 - 36px 圆形
        self.count_label = QLabel("0")
        self.count_label.setFixedSize(36, 36)
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        count_font = QFont(t.FONT_FAMILY, 15)
        count_font.setWeight(t.WEIGHT_SEMIBOLD)
        self.count_label.setFont(count_font)
        self.count_label.setStyleSheet(f"""
            color: {c['text-tertiary']};
            background-color: {c['bg-secondary']};
            border-radius: 18px;
        """)
        header_layout.addWidget(self.count_label, alignment=Qt.AlignmentFlag.AlignVCenter)
        
        return header
        
    def _create_drop_zone(self) -> QPushButton:
        """创建拖放区域 - 精致虚线框"""
        c = self.theme.colors
        t = self.theme
        
        drop_btn = QPushButton()
        drop_btn.setObjectName("appleDropZone")
        drop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        drop_btn.clicked.connect(self._open_file_dialog)
        drop_btn.setFixedHeight(180)
        
        layout = QVBoxLayout(drop_btn)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # 大图标 - 向下箭头，48px，极细
        icon_label = QLabel("↓")
        icon_font = QFont("SF Pro Display", 44)
        icon_font.setWeight(QFont.Weight.Thin)
        icon_label.setFont(icon_font)
        icon_label.setStyleSheet(f"color: {c['text-quaternary']}; background: transparent;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        # 主提示 - 16px
        self.hint_label = QLabel("拖放 PDF 文件到此处")
        hint_font = QFont(t.FONT_FAMILY, t.FONT_SIZE_BODY)
        hint_font.setWeight(t.WEIGHT_MEDIUM)
        self.hint_label.setFont(hint_font)
        self.hint_label.setStyleSheet(f"color: {c['text-secondary']}; background: transparent;")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.hint_label)
        
        # 次提示 - 13px，更淡
        sub_hint = QLabel("或点击选择文件")
        sub_hint_font = QFont(t.FONT_FAMILY, t.FONT_SIZE_FOOTNOTE)
        sub_hint.setFont(sub_hint_font)
        sub_hint.setStyleSheet(f"color: {c['text-tertiary']}; background: transparent;")
        sub_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sub_hint)
        
        return drop_btn
        
    def _create_file_list(self) -> QWidget:
        """创建文件列表 - 精致版"""
        c = self.theme.colors
        
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {c['accent-light']};
                border-radius: 12px;
            }}
        """)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 12)
        layout.setSpacing(8)
        
        # 列表容器
        self.file_list_container = QWidget()
        self.file_list_layout = QVBoxLayout(self.file_list_container)
        self.file_list_layout.setContentsMargins(0, 0, 0, 0)
        self.file_list_layout.setSpacing(6)
        
        layout.addWidget(self.file_list_container)
        
        # 清除按钮 - 更精致
        clear_btn = QPushButton("清除全部")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setFixedHeight(32)
        clear_font = QFont(self.theme.FONT_FAMILY, 12)
        clear_btn.setFont(clear_font)
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {c['text-tertiary']};
                font-size: 12px;
                padding: 4px 12px;
            }}
            QPushButton:hover {{
                color: {c['accent']};
            }}
        """)
        clear_btn.clicked.connect(self.clear_files)
        layout.addWidget(clear_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        return widget
        
    def _create_file_item(self, filepath: str) -> QWidget:
        """创建单个文件项 - 精致版"""
        c = self.theme.colors
        t = self.theme
        
        item = QWidget()
        item.setFixedHeight(40)
        item.setStyleSheet(f"""
            QWidget {{
                background-color: {c['bg-primary']};
                border-radius: 8px;
            }}
        """)
        
        layout = QHBoxLayout(item)
        layout.setContentsMargins(12, 0, 8, 0)
        layout.setSpacing(10)
        
        # 文件图标
        file_icon = QLabel("◊")
        file_icon.setStyleSheet(f"color: {c['accent']}; background: transparent; font-size: 14px;")
        layout.addWidget(file_icon)
        
        # 文件名 - 13px
        filename = os.path.basename(filepath)
        if len(filename) > 28:
            filename = filename[:25] + "…"
        name_label = QLabel(filename)
        name_font = QFont(t.FONT_FAMILY, 13)
        name_label.setFont(name_font)
        name_label.setStyleSheet(f"color: {c['text-primary']}; background: transparent;")
        name_label.setToolTip(filepath)
        layout.addWidget(name_label, 1)
        
        # 删除按钮 - 更精致
        remove_btn = QPushButton("×")
        remove_btn.setFixedSize(24, 24)
        remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_font = QFont(t.FONT_FAMILY, 16)
        remove_btn.setFont(remove_font)
        remove_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {c['text-tertiary']};
                font-size: 16px;
                padding: 0;
            }}
            QPushButton:hover {{
                color: {c['accent']};
            }}
        """)
        remove_btn.clicked.connect(lambda: self._remove_file(filepath))
        layout.addWidget(remove_btn)
        
        return item
        
    def _setup_animations(self):
        """设置动画"""
        self.border_anim = QVariantAnimation(self)
        self.border_anim.setDuration(150)
        self.border_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.border_anim.valueChanged.connect(self._update_border_color)
        
    def _update_border_color(self, color: QColor):
        """更新边框颜色"""
        self.setStyleSheet(f"""
            AppleUploadCard {{
                background-color: {self.theme.BG_PRIMARY};
                border-radius: 20px;
                border: 0.5px solid {color.name()};
            }}
        """)
        
    def _update_drop_zone_style(self):
        """更新拖放区域样式"""
        c = self.theme.colors
        
        if self._is_drag_over:
            style = f"""
                QPushButton#appleDropZone {{
                    background-color: {c['accent-light']};
                    border: 1.5px dashed {self.accent_color};
                    border-radius: 12px;
                }}
            """
        elif self._file_count > 0:
            style = f"""
                QPushButton#appleDropZone {{
                    background-color: rgba(52, 199, 89, 0.06);
                    border: 1.5px solid {c['success']};
                    border-radius: 12px;
                }}
            """
        else:
            style = f"""
                QPushButton#appleDropZone {{
                    background-color: {c['bg-secondary']};
                    border: 1.5px dashed {c['border']};
                    border-radius: 12px;
                }}
                QPushButton#appleDropZone:hover {{
                    background-color: rgba(0, 0, 0, 0.02);
                    border-color: {c['border-hover']};
                }}
            """
        self.drop_zone.setStyleSheet(style)
        
    def _update_file_list(self):
        """更新文件列表显示"""
        while self.file_list_layout.count():
            item = self.file_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        for filepath in self._file_paths:
            file_item = self._create_file_item(filepath)
            self.file_list_layout.addWidget(file_item)
            
        if self._file_count > 0:
            self.drop_zone.hide()
            self.file_list_widget.show()
        else:
            self.drop_zone.show()
            self.file_list_widget.hide()
            
        # 更新计数
        self.count_label.setText(str(self._file_count))
        if self._file_count > 0:
            self.count_label.setStyleSheet(f"""
                color: white;
                background-color: {self.accent_color};
                border-radius: 18px;
                font-weight: 600;
            """)
        else:
            self.count_label.setStyleSheet(f"""
                color: {self.theme.TEXT_TERTIARY};
                background-color: {self.theme.BG_SECONDARY};
                border-radius: 18px;
                font-weight: 600;
            """)
            
        self._update_drop_zone_style()
        
    def _open_file_dialog(self):
        """打开文件选择对话框"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            f"选择{self.title}",
            "",
            "PDF文件 (*.pdf)"
        )
        if file_paths:
            self._add_files(file_paths)
            
    def _add_files(self, file_paths: list):
        """添加文件"""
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
        """移除单个文件"""
        if filepath in self._file_paths:
            self._file_paths.remove(filepath)
            self._file_count = len(self._file_paths)
            self._update_file_list()
            self.file_count_changed.emit(self._file_count)
            
    def clear_files(self):
        """清除所有文件"""
        self._file_paths = []
        self._file_count = 0
        self._update_file_list()
        self.file_count_changed.emit(0)
        
    def get_files(self) -> list:
        """获取文件列表"""
        return self._file_paths.copy()
        
    def get_file_count(self) -> int:
        """获取文件数量"""
        return self._file_count
        
    def enterEvent(self, event):
        """鼠标进入"""
        if not self._is_hovered:
            self._is_hovered = True
            c = self.theme.colors
            self.setStyleSheet(f"""
                AppleUploadCard {{
                    background-color: {c['bg-primary']};
                    border-radius: 20px;
                    border: 0.5px solid rgba(196, 92, 72, 0.3);
                }}
            """)
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        """鼠标离开"""
        if self._is_hovered and not self._is_drag_over:
            self._is_hovered = False
            c = self.theme.colors
            self.setStyleSheet(f"""
                AppleUploadCard {{
                    background-color: {c['bg-primary']};
                    border-radius: 20px;
                    border: 0.5px solid {c['border']};
                }}
            """)
        super().leaveEvent(event)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入"""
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
        """拖拽离开"""
        self._is_drag_over = False
        self._update_drop_zone_style()
        
    def dropEvent(self, event: QDropEvent):
        """拖放事件"""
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
