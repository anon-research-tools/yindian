"""
Ink Navigation - 東方雅韻风格导航栏
使用图标 + 文字的直观设计
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QFrame, QSizePolicy, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve, QVariantAnimation
from PyQt6.QtGui import QFont, QColor, QIcon, QPainter, QPainterPath

from ui.styles.ink_theme import get_ink_theme


class NavItem(QPushButton):
    """
    导航项 - 图标 + 文字设计
    """
    def __init__(self, icon_text: str, label: str, active: bool = False, parent=None):
        super().__init__(parent)
        self.icon_text = icon_text
        self.label_text = label
        self._active = active
        self._hovered = False
        self.theme = get_ink_theme()
        
        self.setObjectName("inkNavItem")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self.setChecked(active)
        
        self._setup_ui()
        self._setup_animations()
        self._update_style()
        
    def _setup_ui(self):
        """设置UI布局"""
        self.setFixedSize(64, 64)
        
        # 垂直布局：图标 + 文字
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 6)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 图标
        self.icon_label = QLabel(self.icon_text)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet(f"""
            font-size: 22px;
            background: transparent;
        """)
        layout.addWidget(self.icon_label)
        
        # 文字
        self.text_label = QLabel(self.label_text)
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont("PingFang SC", 10)
        font.setWeight(QFont.Weight.Medium)
        self.text_label.setFont(font)
        self.text_label.setStyleSheet("background: transparent;")
        layout.addWidget(self.text_label)
        
    def _setup_animations(self):
        """设置动画"""
        # 颜色动画
        self.color_anim = QVariantAnimation(self)
        self.color_anim.setDuration(200)
        self.color_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.color_anim.valueChanged.connect(self._update_color)
        
    def _update_color(self, color: QColor):
        """更新文字颜色"""
        if not self._active:
            self.text_label.setStyleSheet(f"""
                color: {color.name()};
                background: transparent;
            """)
            self.icon_label.setStyleSheet(f"""
                font-size: 22px;
                color: {color.name()};
                background: transparent;
            """)
            
    def _update_style(self):
        """更新样式"""
        c = self.theme.colors
        
        if self._active:
            # 激活状态 - 朱砂色指示
            self.setStyleSheet(f"""
                QPushButton#inkNavItem {{
                    background-color: transparent;
                    border: none;
                    border-radius: 12px;
                }}
            """)
            self.icon_label.setStyleSheet(f"""
                font-size: 22px;
                color: {c['primary']};
                background: transparent;
            """)
            self.text_label.setStyleSheet(f"""
                color: {c['primary']};
                font-weight: 600;
                background: transparent;
            """)
        else:
            # 非激活状态
            self.setStyleSheet(f"""
                QPushButton#inkNavItem {{
                    background-color: transparent;
                    border: none;
                    border-radius: 12px;
                }}
                QPushButton#inkNavItem:hover {{
                    background-color: rgba(255, 255, 255, 0.05);
                }}
            """)
            self.icon_label.setStyleSheet(f"""
                font-size: 22px;
                color: {c['text-muted']};
                background: transparent;
            """)
            self.text_label.setStyleSheet(f"""
                color: {c['text-muted']};
                background: transparent;
            """)
            
    def set_active(self, active: bool):
        """设置激活状态"""
        self._active = active
        self.setChecked(active)
        self._update_style()
        
    def enterEvent(self, event):
        """鼠标进入"""
        if not self._active:
            self._hovered = True
            c = self.theme.colors
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor(c['text-muted']))
            self.color_anim.setEndValue(QColor(c['text-inverse']))
            self.color_anim.start()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        """鼠标离开"""
        if not self._active:
            self._hovered = False
            c = self.theme.colors
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor(c['text-inverse']))
            self.color_anim.setEndValue(QColor(c['text-muted']))
            self.color_anim.start()
        super().leaveEvent(event)


class InkNavigation(QWidget):
    """
    東方雅韻风格导航栏
    
    特点：
    - 深色背景（墨色）
    - 图标+文字导航项
    - 朱砂色激活指示
    - 底部Logo
    """
    
    page_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.theme = get_ink_theme()
        self._current_page = 'home'
        self.nav_items = {}
        
        self._init_ui()
        
    def _init_ui(self):
        """初始化界面"""
        c = self.theme.colors
        
        # 设置固定宽度
        self.setFixedWidth(88)
        self.setStyleSheet(f"""
            InkNavigation {{
                background-color: {c['bg-sidebar']};
            }}
        """)
        
        # 主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 24, 8, 24)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        
        # === Logo区域 ===
        logo_container = QWidget()
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setSpacing(8)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Logo印章样式
        self.logo = QLabel("引")
        self.logo.setFixedSize(44, 44)
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo.setStyleSheet(f"""
            QLabel {{
                background-color: {c['primary']};
                color: {c['text-inverse']};
                font-family: "LXGW WenKai", "KaiTi", serif;
                font-size: 22px;
                font-weight: 700;
                border-radius: 10px;
                border: 2px solid rgba(255, 255, 255, 0.1);
            }}
        """)
        logo_layout.addWidget(self.logo, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # 品牌名
        brand = QLabel("引典")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_font = QFont("PingFang SC", 11)
        brand_font.setWeight(QFont.Weight.Bold)
        brand.setFont(brand_font)
        brand.setStyleSheet(f"color: {c['text-inverse']};")
        logo_layout.addWidget(brand)
        
        layout.addWidget(logo_container)
        layout.addSpacing(32)
        
        # === 导航项区域 ===
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(16)  # 增加导航项间距
        nav_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        
        # 首页
        home_item = NavItem("◈", "首页", active=True)
        home_item.clicked.connect(lambda: self._on_nav_click('home'))
        nav_layout.addWidget(home_item)
        self.nav_items['home'] = home_item
        
        # 历史
        history_item = NavItem("◉", "历史")
        history_item.clicked.connect(lambda: self._on_nav_click('history'))
        nav_layout.addWidget(history_item)
        self.nav_items['history'] = history_item
        
        # 设置
        settings_item = NavItem("◐", "设置")
        settings_item.clicked.connect(lambda: self._on_nav_click('settings'))
        nav_layout.addWidget(settings_item)
        self.nav_items['settings'] = settings_item
        
        layout.addWidget(nav_container)
        
        # 弹性间距
        layout.addStretch(1)
        
        # === 底部帮助 ===
        help_item = NavItem("?", "帮助")
        help_item.clicked.connect(lambda: self.page_changed.emit('help'))
        layout.addWidget(help_item)
        
    def _on_nav_click(self, page: str):
        """处理导航点击"""
        if page == self._current_page:
            return
            
        # 更新所有导航项状态
        for key, item in self.nav_items.items():
            item.set_active(key == page)
            
        self._current_page = page
        self.page_changed.emit(page)
        
    def set_active_page(self, page: str):
        """设置当前页面"""
        if page in self.nav_items:
            self._on_nav_click(page)
