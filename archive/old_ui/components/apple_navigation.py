"""
Apple Navigation - 极简精致导航栏

设计特点：
- 88px 宽度（Apple 标准侧边栏）
- 60px 图标区域
- 精致的图标符号
- 微妙的激活状态
- 完美的间距系统
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton
)
from PyQt6.QtCore import Qt, pyqtSignal, QEasingCurve, QVariantAnimation, QSize
from PyQt6.QtGui import QFont, QColor

from ui.styles.apple_theme import get_apple_theme


class AppleNavItem(QPushButton):
    """
    Apple 风格导航项 - 精致版
    
    尺寸：64 x 60px
    图标：24px
    标签：10px
    """
    
    def __init__(self, icon: str, label: str, active: bool = False, parent=None):
        super().__init__(parent)
        self.icon_text = icon
        self.label_text = label
        self._active = active
        self.theme = get_apple_theme()
        
        self.setObjectName("appleNavItem")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(64, 60)
        
        self._setup_ui()
        self._setup_animations()
        self._update_style()
        
    def _setup_ui(self):
        """设置UI - 完美对齐"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 6)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 图标 - 24px，轻盈字重
        self.icon_label = QLabel(self.icon_text)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setFixedHeight(26)
        icon_font = QFont("SF Pro Display", 20)
        icon_font.setWeight(QFont.Weight.Light)
        self.icon_label.setFont(icon_font)
        self.icon_label.setStyleSheet("background: transparent;")
        layout.addWidget(self.icon_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # 标签 - 10px，中等字重
        self.text_label = QLabel(self.label_text)
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text_font = QFont("PingFang SC", 10)
        text_font.setWeight(QFont.Weight.Medium)
        self.text_label.setFont(text_font)
        self.text_label.setStyleSheet("background: transparent;")
        layout.addWidget(self.text_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
    def _setup_animations(self):
        """设置颜色动画"""
        self.color_anim = QVariantAnimation(self)
        self.color_anim.setDuration(120)
        self.color_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.color_anim.valueChanged.connect(self._update_color)
        
    def _update_color(self, color: QColor):
        """更新颜色"""
        if not self._active:
            self.icon_label.setStyleSheet(f"color: {color.name()}; background: transparent;")
            self.text_label.setStyleSheet(f"color: {color.name()}; background: transparent;")
            
    def _update_style(self):
        """更新样式 - 精致版"""
        c = self.theme.colors
        
        if self._active:
            # 激活状态 - 白色图标 + 微妙背景
            self.setStyleSheet("""
                QPushButton#appleNavItem {
                    background-color: rgba(255, 255, 255, 0.08);
                    border: none;
                    border-radius: 10px;
                }
            """)
            self.icon_label.setStyleSheet("color: #FFFFFF; background: transparent;")
            self.text_label.setStyleSheet("color: #FFFFFF; background: transparent;")
        else:
            # 非激活状态 - 灰色图标
            self.setStyleSheet("""
                QPushButton#appleNavItem {
                    background-color: transparent;
                    border: none;
                    border-radius: 10px;
                }
                QPushButton#appleNavItem:hover {
                    background-color: rgba(255, 255, 255, 0.04);
                }
            """)
            self.icon_label.setStyleSheet("color: #8E8E93; background: transparent;")
            self.text_label.setStyleSheet("color: #8E8E93; background: transparent;")
            
    def set_active(self, active: bool):
        """设置激活状态"""
        self._active = active
        self._update_style()
        
    def enterEvent(self, event):
        """鼠标进入 - 平滑过渡"""
        if not self._active:
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor("#8E8E93"))
            self.color_anim.setEndValue(QColor("#C7C7CC"))
            self.color_anim.start()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        """鼠标离开"""
        if not self._active:
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor("#C7C7CC"))
            self.color_anim.setEndValue(QColor("#8E8E93"))
            self.color_anim.start()
        super().leaveEvent(event)


class AppleNavigation(QWidget):
    """
    Apple 风格导航栏 - 精致版
    
    宽度：88px（标准侧边栏）
    背景：深色（Apple 深色模式）
    """
    
    page_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.theme = get_apple_theme()
        self._current_page = 'home'
        self.nav_items = {}
        
        self._init_ui()
        
    def _init_ui(self):
        """初始化界面 - 精致版"""
        # 设置固定宽度
        self.setFixedWidth(88)
        self.setStyleSheet("""
            AppleNavigation {
                background-color: #1C1C1E;
            }
        """)
        
        # 主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        
        # === Logo - 精致印章 ===
        logo_container = QWidget()
        logo_container.setFixedSize(64, 56)
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setSpacing(4)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Logo
        logo = QLabel("引")
        logo.setFixedSize(32, 32)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_font = QFont("PingFang SC", 14)
        logo_font.setWeight(QFont.Weight.Bold)
        logo.setFont(logo_font)
        logo.setStyleSheet("""
            background-color: #C45C48;
            color: white;
            border-radius: 8px;
        """)
        logo_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(logo_container)
        layout.addSpacing(20)
        
        # === 导航项 ===
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(4)
        
        # 首页
        home_item = AppleNavItem("◯", "首页", active=True)
        home_item.clicked.connect(lambda: self._on_nav_click('home'))
        nav_layout.addWidget(home_item, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.nav_items['home'] = home_item
        
        # 历史
        history_item = AppleNavItem("◷", "历史")
        history_item.clicked.connect(lambda: self._on_nav_click('history'))
        nav_layout.addWidget(history_item, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.nav_items['history'] = history_item
        
        # 设置
        settings_item = AppleNavItem("◑", "设置")
        settings_item.clicked.connect(lambda: self._on_nav_click('settings'))
        nav_layout.addWidget(settings_item, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.nav_items['settings'] = settings_item
        
        layout.addWidget(nav_container)
        layout.addStretch()
        
        # === 底部帮助 ===
        help_item = AppleNavItem("?", "帮助")
        help_item.clicked.connect(lambda: self.page_changed.emit('help'))
        layout.addWidget(help_item, alignment=Qt.AlignmentFlag.AlignHCenter)
        
    def _on_nav_click(self, page: str):
        """处理导航点击"""
        if page == self._current_page:
            return
            
        for key, item in self.nav_items.items():
            item.set_active(key == page)
            
        self._current_page = page
        self.page_changed.emit(page)
        
    def set_active_page(self, page: str):
        """设置当前页面"""
        if page in self.nav_items:
            self._on_nav_click(page)
