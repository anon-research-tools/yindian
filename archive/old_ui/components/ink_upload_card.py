"""
Ink Upload Card - 宣纸风格上传卡片
融合古籍元素与现代交互
"""
import os
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QWidget, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import pyqtSignal, Qt, QPropertyAnimation, QVariantAnimation, QEasingCurve, QTimer
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QFont, QColor, QPainter, QPainterPath, QLinearGradient

from ui.styles.ink_theme import get_ink_theme


class InkUploadCard(QFrame):
    """
    宣纸风格上传卡片
    
    设计特点：
    - 宣纸纹理背景
    - 朱砂色强调边框
    - 水墨渐变效果
    - 文件列表展示
    """
    
    files_added = pyqtSignal(list)
    file_count_changed = pyqtSignal(int)
    
    def __init__(
        self,
        card_type: str = "source",
        title: str = "原书文献",
        subtitle: str = "待比对的古籍原文",
        icon: str = "◈",
        accent_color: str = None,
        parent=None
):
        super().__init__(parent)
        self.card_type = card_type
        self.title = title
        self.subtitle = subtitle
        self.icon = icon
        self.theme = get_ink_theme()
        self.accent_color = accent_color or self.theme.CINNABAR
        
        self._file_paths = []
        self._file_count = 0
        self._is_drag_over = False
        self._is_hovered = False
        
        self._init_ui()
        self.setAcceptDrops(True)
        self._setup_animations()
        
    def _init_ui(self):
        """初始化UI"""
        c = self.theme.colors
        
        # 主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # === 头部 ===
        header = self._create_header()
        layout.addWidget(header)
        
        # === 拖放区域 ===
        self.drop_zone = self._create_drop_zone()
        layout.addWidget(self.drop_zone, 1)
        
        # === 文件列表区域 ===
        self.file_list_widget = self._create_file_list()
        layout.addWidget(self.file_list_widget)
        
        # 初始状态
        self.file_list_widget.hide()
        
        # 应用样式
        self._apply_card_style()
        self._update_drop_zone_style()
        
    def _create_header(self) -> QWidget:
        """创建头部"""
        c = self.theme.colors
        f = self.theme.FONTS
        
        header = QWidget()
        header.setFixedHeight(60)
        header.setStyleSheet(f"""
            QWidget {{
                background-color: {c['bg-card']};
                border-bottom: 1px solid {c['border-default']};
                border-top-left-radius: 16px;
                border-top-right-radius: 16px;
            }}
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(10)
        
        # 图标 + 色点
        icon_container = QWidget()
        icon_layout = QHBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setSpacing(8)
        
        # 朱砂色圆点
        dot = QLabel()
        dot.setFixedSize(10, 10)
        dot.setStyleSheet(f"""
            background-color: {self.accent_color};
            border-radius: 5px;
        """)
        icon_layout.addWidget(dot)
        
        # 图标
        icon_label = QLabel(self.icon)
        icon_font = QFont(f['display'], 16)
        icon_label.setFont(icon_font)
        icon_label.setStyleSheet(f"color: {c['text-primary']}; background: transparent;")
        icon_layout.addWidget(icon_label)
        
        layout.addWidget(icon_container)
        
        # 标题区域
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)
        
        # 主标题 - 使用文楷
        title_label = QLabel(self.title)
        title_font = QFont(f['display'], 16)
        title_font.setWeight(QFont.Weight.Medium)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {c['text-primary']}; background: transparent;")
        title_layout.addWidget(title_label)
        
        # 副标题
        subtitle_label = QLabel(self.subtitle)
        subtitle_font = QFont(f['ui'], 11)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet(f"color: {c['text-muted']}; background: transparent;")
        title_layout.addWidget(subtitle_label)
        
        layout.addWidget(title_container, 1)
        
        # 文件计数
        self.count_label = QLabel("0")
        self.count_label.setFixedSize(28, 28)
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        count_font = QFont(f['ui'], 11)
        count_font.setWeight(QFont.Weight.Bold)
        self.count_label.setFont(count_font)
        self.count_label.setStyleSheet(f"""
            color: {c['text-muted']};
            background-color: {c['bg-main']};
            border-radius: 14px;
        """)
        layout.addWidget(self.count_label)
        
        return header
        
    def _create_drop_zone(self) -> QPushButton:
        """创建拖放区域"""
        c = self.theme.colors
        f = self.theme.FONTS
        
        drop_btn = QPushButton()
        drop_btn.setObjectName("inkDropZone")
        drop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        drop_btn.clicked.connect(self._open_file_dialog)
        drop_btn.setFixedHeight(180)
        
        layout = QVBoxLayout(drop_btn)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 装饰图案 - 古籍纹样
        pattern_label = QLabel("❧")
        pattern_font = QFont(f['display'], 48)
        pattern_label.setFont(pattern_font)
        pattern_label.setStyleSheet(f"""
            color: {c['border-strong']};
            background: transparent;
        """)
        pattern_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(pattern_label)
        
        # 主提示文字
        self.hint_label = QLabel("点击或拖放 PDF 文件")
        hint_font = QFont(f['body'], 16)
        self.hint_label.setFont(hint_font)
        self.hint_label.setStyleSheet(f"""
            color: {c['text-secondary']};
            background: transparent;
        """)
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.hint_label)
        
        # 次提示
        sub_hint = QLabel("支持批量上传")
        sub_hint_font = QFont(f['ui'], 13)
        sub_hint.setFont(sub_hint_font)
        sub_hint.setStyleSheet(f"""
            color: {c['text-muted']};
            background: transparent;
        """)
        sub_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sub_hint)
        
        return drop_btn
        
    def _create_file_list(self) -> QWidget:
        """创建文件列表"""
        c = self.theme.colors
        
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {c['primary-pale']};
                border-bottom-left-radius: 16px;
                border-bottom-right-radius: 16px;
            }}
        """)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        # 列表容器
        self.file_list_container = QWidget()
        self.file_list_layout = QVBoxLayout(self.file_list_container)
        self.file_list_layout.setContentsMargins(0, 0, 0, 0)
        self.file_list_layout.setSpacing(6)
        self.file_list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        layout.addWidget(self.file_list_container)
        
        # 清除按钮
        clear_btn = QPushButton("清除全部")
        clear_btn.setObjectName("inkGhost")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setFixedHeight(32)
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {c['text-muted']};
                font-size: 12px;
                padding: 4px 12px;
            }}
            QPushButton:hover {{
                color: {c['primary']};
            }}
        """)
        clear_btn.clicked.connect(self.clear_files)
        layout.addWidget(clear_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        return widget
        
    def _create_file_item(self, filepath: str) -> QWidget:
        """创建单个文件项"""
        c = self.theme.colors
        f = self.theme.FONTS
        
        item = QWidget()
        item.setFixedHeight(36)
        item.setStyleSheet(f"""
            QWidget {{
                background-color: {c['bg-elevated']};
                border-radius: 8px;
                border: 1px solid {c['border-default']};
            }}
        """)
        
        layout = QHBoxLayout(item)
        layout.setContentsMargins(12, 0, 8, 0)
        layout.setSpacing(8)
        
        # PDF 图标
        pdf_icon = QLabel("📄")
        pdf_icon.setStyleSheet("background: transparent; font-size: 14px;")
        layout.addWidget(pdf_icon)
        
        # 文件名
        filename = os.path.basename(filepath)
        if len(filename) > 30:
            filename = filename[:27] + "..."
        name_label = QLabel(filename)
        name_font = QFont(f['ui'], 12)
        name_label.setFont(name_font)
        name_label.setStyleSheet(f"color: {c['text-primary']}; background: transparent;")
        name_label.setToolTip(filepath)
        layout.addWidget(name_label, 1)
        
        # 删除按钮
        remove_btn = QPushButton("✕")
        remove_btn.setFixedSize(20, 20)
        remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {c['text-muted']};
                font-size: 12px;
                padding: 0;
            }}
            QPushButton:hover {{
                color: {c['primary']};
            }}
        """)
        remove_btn.clicked.connect(lambda: self._remove_file(filepath))
        layout.addWidget(remove_btn)
        
        return item
        
    def _apply_card_style(self):
        """应用卡片样式"""
        c = self.theme.colors
        self.setStyleSheet(f"""
            InkUploadCard {{
                background-color: {c['bg-card']};
                border: 1px solid {c['border-default']};
                border-radius: 16px;
            }}
        """)
        
    def _update_drop_zone_style(self):
        """更新拖放区域样式"""
        c = self.theme.colors
        
        if self._is_drag_over:
            style = f"""
                QPushButton#inkDropZone {{
                    background-color: {c['primary-pale']};
                    border: 2px dashed {self.accent_color};
                    border-radius: 0 0 16px 16px;
                }}
            """
        elif self._file_count > 0:
            style = f"""
                QPushButton#inkDropZone {{
                    background-color: {c['success-pale']};
                    border: none;
                    border-radius: 0;
                    border-bottom: 1px solid {c['border-default']};
                }}
            """
        else:
            style = f"""
                QPushButton#inkDropZone {{
                    background-color: {c['bg-main']};
                    border: 2px dashed {c['border-default']};
                    border-radius: 0 0 16px 16px;
                }}
                QPushButton#inkDropZone:hover {{
                    background-color: {c['bg-hover']};
                    border-color: {c['border-cinnabar']};
                }}
            """
        
        self.drop_zone.setStyleSheet(style)
        
    def _setup_animations(self):
        """设置动画"""
        self.border_anim = QVariantAnimation(self)
        self.border_anim.setDuration(250)
        self.border_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.border_anim.valueChanged.connect(self._update_border_color)
        
    def _update_border_color(self, color: QColor):
        """更新边框颜色"""
        c = self.theme.colors
        self.setStyleSheet(f"""
            InkUploadCard {{
                background-color: {c['bg-card']};
                border: 1px solid {color.name()};
                border-radius: 16px;
            }}
        """)
        
    def _update_file_list(self):
        """更新文件列表显示"""
        # 清除现有项
        while self.file_list_layout.count():
            item = self.file_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        # 添加文件项
        for filepath in self._file_paths:
            file_item = self._create_file_item(filepath)
            self.file_list_layout.addWidget(file_item)
            
        # 显示/隐藏列表区域
        if self._file_count > 0:
            self.file_list_widget.show()
            self.hint_label.setText(f"已添加 {self._file_count} 个文件")
            self.hint_label.setStyleSheet(f"color: {self.theme.colors['success']};")
        else:
            self.file_list_widget.hide()
            self.hint_label.setText("点击或拖放 PDF 文件")
            self.hint_label.setStyleSheet(f"color: {self.theme.colors['text-secondary']};")
            
        # 更新计数
        self.count_label.setText(str(self._file_count))
        if self._file_count > 0:
            self.count_label.setStyleSheet(f"""
                color: {self.theme.colors['text-inverse']};
                background-color: {self.accent_color};
                border-radius: 14px;
                font-weight: bold;
            """)
        else:
            self.count_label.setStyleSheet(f"""
                color: {self.theme.colors['text-muted']};
                background-color: {self.theme.colors['bg-main']};
                border-radius: 14px;
                font-weight: bold;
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
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor(0, 0, 0, 20))
            self.border_anim.setEndValue(QColor(self.accent_color))
            self.border_anim.start()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        """鼠标离开"""
        if self._is_hovered and not self._is_drag_over:
            self._is_hovered = False
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor(self.accent_color))
            self.border_anim.setEndValue(QColor(0, 0, 0, 20))
            self.border_anim.start()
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
