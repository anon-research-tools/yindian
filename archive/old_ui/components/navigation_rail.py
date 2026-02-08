"""
NavigationRail - 左侧导航栏组件
Japanese-Swiss 设计风格的垂直导航栏
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFrame
from PyQt6.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve, QVariantAnimation, QSize
from PyQt6.QtGui import QFont, QColor

from ui.styles.responsive import get_responsive_manager
from ui.strings import get_string as _


class NavButton(QPushButton):
    """导航按钮组件 - 增强交互效果"""

    def __init__(self, icon_text: str, active: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("navButton")
        self.icon_text = icon_text
        self._active = active
        self._responsive = get_responsive_manager()
        self.setFixedSize(40, 40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setText(icon_text)
        font = QFont("PingFang SC", 18)
        font.setWeight(QFont.Weight.Medium)
        self.setFont(font)
        self._setup_animations()
        self._update_style()

    def _update_responsive_size(self):
        """更新响应式尺寸 - 固定 40x40"""
        self.setFixedSize(40, 40)

    def sizeHint(self):
        """返回推荐大小"""
        return QSize(40, 40)

    def update_responsive_size(self):
        """公开方法 - 供外部调用更新尺寸"""
        self.setFixedSize(40, 40)

    def _setup_animations(self):
        """设置悬停动画效果"""
        # 颜色动画
        self.color_anim = QVariantAnimation(self)
        self.color_anim.setDuration(200)
        self.color_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.color_anim.valueChanged.connect(self._update_color)

    def _update_color(self, color: QColor):
        """更新按钮颜色"""
        if not self._active:
            self.setStyleSheet(f"""
                QPushButton#navButton {{
                    background-color: transparent;
                    border: none;
                    color: {color.name()};
                    font-size: 18px;
                    font-family: 'PingFang SC', sans-serif;
                    padding: 0;
                    min-height: 40px; max-height: 40px;
                    min-width: 40px; max-width: 40px;
                    border-radius: 8px;
                }}
                QPushButton#navButton:hover {{
                    background-color: rgba(255, 255, 255, 0.08);
                    color: #FFFFFF;
                }}
            """)

    def set_active(self, active: bool):
        """设置活跃状态"""
        self._active = active
        self._update_style()

    def is_active(self) -> bool:
        """获取活跃状态"""
        return self._active

    def _update_style(self):
        """更新按钮样式"""
        if self._active:
            self.setStyleSheet("""
                QPushButton#navButton {
                    background-color: rgba(255, 255, 255, 0.15);
                    border: none;
                    color: #FFFFFF;
                    font-size: 18px;
                    font-family: 'PingFang SC', sans-serif;
                    padding: 0;
                    min-height: 40px; max-height: 40px;
                    min-width: 40px; max-width: 40px;
                    border-radius: 8px;
                }
                QPushButton#navButton:hover {
                    background-color: rgba(255, 255, 255, 0.2);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton#navButton {
                    background-color: transparent;
                    border: none;
                    color: #AAAAAA;
                    font-size: 18px;
                    font-family: 'PingFang SC', sans-serif;
                    padding: 0;
                    min-height: 40px; max-height: 40px;
                    min-width: 40px; max-width: 40px;
                    border-radius: 8px;
                }
                QPushButton#navButton:hover {
                    background-color: rgba(255, 255, 255, 0.08);
                    color: #FFFFFF;
                }
            """)

    def enterEvent(self, event):
        """鼠标进入动画"""
        if not self._active:
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor("#AAAAAA"))
            self.color_anim.setEndValue(QColor("#FFFFFF"))
            self.color_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """鼠标离开动画"""
        if not self._active:
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor("#FFFFFF"))
            self.color_anim.setEndValue(QColor("#AAAAAA"))
            self.color_anim.start()
        super().leaveEvent(event)


class NavigationRail(QWidget):
    """
    导航栏组件
    结构: 顶部Logo + 中部导航 + 底部帮助
    """

    page_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._responsive = get_responsive_manager()

        nav_width = self._responsive.get_nav_width()
        self.setFixedWidth(nav_width)
        self.setStyleSheet("background-color: rgba(30, 30, 30, 0.85);")

        self.nav_buttons = {}
        self._current_page = 'home'

        self._init_ui()

        self._responsive.breakpoint_changed.connect(self._on_breakpoint_changed)

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 24, 0, 24)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        # Logo
        logo = self._create_logo()
        layout.addWidget(logo, 0, Qt.AlignmentFlag.AlignHCenter)

        layout.addSpacing(24)

        # 导航项
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(12)  # 導航按鈕間距
        nav_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        # Home — 用单字文本替代 emoji，在 PyQt6 中渲染更清晰
        home_btn = NavButton("首", active=True)
        home_btn.clicked.connect(lambda: self._on_nav_click('home'))
        home_btn.setToolTip(_('nav_home'))
        home_btn.setAccessibleName(_('nav_home'))
        self.nav_buttons['home'] = home_btn
        nav_layout.addWidget(home_btn, 0, Qt.AlignmentFlag.AlignHCenter)

        # History
        history_btn = NavButton("历", active=False)
        history_btn.clicked.connect(lambda: self._on_nav_click('history'))
        history_btn.setToolTip(_('nav_history'))
        history_btn.setAccessibleName(_('nav_history'))
        self.nav_buttons['history'] = history_btn
        nav_layout.addWidget(history_btn, 0, Qt.AlignmentFlag.AlignHCenter)

        # Settings
        settings_btn = NavButton("设", active=False)
        settings_btn.clicked.connect(lambda: self._on_nav_click('settings'))
        settings_btn.setToolTip(_('nav_settings'))
        settings_btn.setAccessibleName(_('nav_settings'))
        self.nav_buttons['settings'] = settings_btn
        nav_layout.addWidget(settings_btn, 0, Qt.AlignmentFlag.AlignHCenter)

        layout.addLayout(nav_layout)

        # 弹性间距
        layout.addStretch(1)

        # 帮助
        help_btn = NavButton("？", active=False)
        help_btn.setToolTip(_('nav_help'))
        help_btn.setAccessibleName(_('nav_help'))
        help_btn.setStyleSheet("""
            QPushButton#navButton {
                background-color: transparent;
                border: none;
                color: #3B82F6;
                font-size: 18px;
                font-family: 'PingFang SC', sans-serif;
                padding: 0;
                min-height: 40px; max-height: 40px;
                min-width: 40px; max-width: 40px;
                border-radius: 8px;
            }
            QPushButton#navButton:hover {
                background-color: rgba(59, 130, 246, 0.1);
                border-radius: 8px;
            }
        """)
        help_btn.clicked.connect(lambda: self.page_changed.emit('help'))
        layout.addWidget(help_btn, 0, Qt.AlignmentFlag.AlignHCenter)

    def _create_logo(self) -> QWidget:
        """创建 Logo - 極簡方形"""
        logo = QLabel("引")
        logo.setFixedSize(32, 32)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet("""
            QLabel {
                background-color: #DC2626;
                color: #FFFFFF;
                font-size: 16px;
                font-weight: 700;
                letter-spacing: 1px;
                border-radius: 6px;
                padding-left: 1px;
            }
        """)
        return logo

    def _on_nav_click(self, page: str):
        """处理导航点击"""
        if page == self._current_page:
            return

        for key, btn in self.nav_buttons.items():
            btn.set_active(key == page)

        self._current_page = page
        self.page_changed.emit(page)

    def set_active_page(self, page: str):
        """设置活跃页面"""
        if page in self.nav_buttons:
            self._on_nav_click(page)

    def _on_breakpoint_changed(self, breakpoint: str):
        """响应断点变化"""
        self.update_responsive_layout()

    def update_responsive_layout(self):
        """更新响应式布局"""
        nav_width = self._responsive.get_nav_width()
        self.setFixedWidth(nav_width)

        for btn in self.nav_buttons.values():
            btn.update_responsive_size()
