"""
Navigation rail component - 72px dark sidebar.
"""
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QWidget, QPushButton, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QCursor

from ui.design.tokens import Tokens
from ui.design.icons import Icons


class NavButton(QPushButton):
    """Navigation button with icon and optional label."""

    def __init__(
        self,
        icon_name: str,
        label: str = "",
        tooltip: str = "",
        parent=None
    ):
        super().__init__(parent)

        self._icon_name = icon_name
        self._label = label
        self._is_active = False

        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFixedSize(56, 56)

        if tooltip:
            self.setToolTip(tooltip)

        self._update_style()

    def _update_style(self):
        """Update button appearance based on active state."""
        c = Tokens.colors
        r = Tokens.radius

        # Icon color based on state (use hex colors for SVG compatibility)
        # Active: full white, Inactive: semi-transparent white (~60% opacity = #999999 on dark bg)
        icon_color = "#FFFFFF" if self._is_active else "#9A9A9E"
        icon = Icons.get(self._icon_name, color=icon_color, size=24)
        self.setIcon(icon)
        self.setIconSize(QSize(24, 24))

        if self._is_active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: rgba(255, 255, 255, 0.12);
                    border: none;
                    border-radius: {r.MD}px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    border: none;
                    border-radius: {r.MD}px;
                }}
                QPushButton:hover {{
                    background-color: rgba(255, 255, 255, 0.08);
                }}
            """)

    def set_active(self, active: bool):
        """Set active state."""
        if self._is_active != active:
            self._is_active = active
            self._update_style()

    def is_active(self) -> bool:
        """Check if button is active."""
        return self._is_active


class NavRail(QFrame):
    """
    Dark navigation rail with icon buttons.

    Signals:
        page_changed(str): Emitted when navigation button is clicked.
                          Values: 'home', 'history', 'settings', 'help'
    """

    page_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self._buttons = {}
        self._current_page = 'home'

        self._init_ui()

    def _init_ui(self):
        """Initialize the navigation rail."""
        c = Tokens.colors
        s = Tokens.spacing

        # Rail styling
        self.setStyleSheet(f"""
            NavRail {{
                background-color: {c.BG_NAV};
            }}
        """)
        self.setFixedWidth(s.NAV_WIDTH)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 16, 8, 16)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Logo area
        logo_container = QWidget()
        logo_container.setFixedHeight(56)
        logo_container.setStyleSheet("background-color: transparent;")
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo = QLabel("引")
        logo.setFixedSize(40, 40)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_font = QFont()
        logo_font.setFamilies(["PingFang SC", "Songti SC"])
        logo_font.setPointSize(20)
        logo_font.setWeight(QFont.Weight.Bold)
        logo.setFont(logo_font)
        logo.setStyleSheet(f"""
            QLabel {{
                background-color: {c.ACCENT};
                color: {c.TEXT_ON_ACCENT};
                border-radius: 8px;
            }}
        """)
        logo_layout.addWidget(logo)
        layout.addWidget(logo_container)

        # Spacer
        layout.addSpacing(16)

        # Navigation buttons
        nav_items = [
            ('home', 'home', '主页', '主页 - 上传和处理文档'),
            ('history', 'history', '历史', '处理历史 (Ctrl+H)'),
        ]

        for page_id, icon_name, label, tooltip in nav_items:
            btn = NavButton(icon_name, label, tooltip)
            btn.clicked.connect(lambda checked, p=page_id: self._on_button_clicked(p))
            self._buttons[page_id] = btn
            layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        # Flexible spacer to push bottom items down
        layout.addStretch(1)

        # Bottom section: settings and help
        bottom_items = [
            ('settings', 'settings', '设置', '设置 (Ctrl+,)'),
            ('help', 'help-circle', '帮助', '帮助'),
        ]

        for page_id, icon_name, label, tooltip in bottom_items:
            btn = NavButton(icon_name, label, tooltip)
            btn.clicked.connect(lambda checked, p=page_id: self._on_button_clicked(p))
            self._buttons[page_id] = btn
            layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        # Set initial active state
        self._buttons['home'].set_active(True)

    def _on_button_clicked(self, page_id: str):
        """Handle navigation button click."""
        # Update active states
        for pid, btn in self._buttons.items():
            btn.set_active(pid == page_id)

        self._current_page = page_id
        self.page_changed.emit(page_id)

    def set_active_page(self, page_id: str):
        """Programmatically set active page."""
        if page_id in self._buttons:
            self._on_button_clicked(page_id)

    def get_current_page(self) -> str:
        """Get currently active page."""
        return self._current_page
