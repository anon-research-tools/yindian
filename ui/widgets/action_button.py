"""
Action button component - Primary and secondary styled buttons.
"""
from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QCursor

from ui.design.tokens import Tokens
from ui.design.icons import Icons


class ActionButton(QPushButton):
    """
    Styled action button with primary/secondary variants.

    Usage:
        # Primary button (default)
        btn = ActionButton("Start", variant="primary")

        # Secondary button
        btn = ActionButton("Cancel", variant="secondary")

        # With icon
        btn = ActionButton("Download", icon="download")
    """

    def __init__(
        self,
        text: str = "",
        variant: str = "primary",
        icon: str = None,
        parent=None
    ):
        super().__init__(text, parent)

        self._variant = variant
        self._icon_name = icon

        self._init_style()

    def _init_style(self):
        """Initialize button styling."""
        c = Tokens.colors
        r = Tokens.radius
        f = Tokens.fonts

        # Set cursor
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        # Set font
        font = QFont()
        font.setFamilies(["SF Pro Text", "PingFang SC"])
        font.setPointSize(15)
        font.setWeight(QFont.Weight.Medium)
        self.setFont(font)

        # Set fixed height
        self.setFixedHeight(44)
        self.setMinimumWidth(100)

        # Apply variant-specific styling
        if self._variant == "secondary":
            self.setObjectName("secondary")
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: {c.TEXT_SECONDARY};
                    border: 1px solid {c.BORDER};
                    border-radius: {r.BASE}px;
                    padding: 0 24px;
                }}
                QPushButton:hover {{
                    background-color: rgba(0, 0, 0, 0.03);
                    border-color: {c.BORDER_HOVER};
                    color: {c.TEXT_PRIMARY};
                }}
                QPushButton:pressed {{
                    background-color: rgba(0, 0, 0, 0.05);
                }}
                QPushButton:disabled {{
                    color: {c.TEXT_QUATERNARY};
                    border-color: {c.BORDER};
                }}
            """)
        else:  # primary
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {c.ACCENT};
                    color: {c.TEXT_ON_ACCENT};
                    border: none;
                    border-radius: {r.BASE}px;
                    padding: 0 24px;
                }}
                QPushButton:hover {{
                    background-color: {c.ACCENT_HOVER};
                }}
                QPushButton:pressed {{
                    background-color: #A84838;
                }}
                QPushButton:disabled {{
                    background-color: {c.TEXT_QUATERNARY};
                }}
            """)

        # Set icon if provided
        if self._icon_name:
            color = c.TEXT_ON_ACCENT if self._variant == "primary" else c.TEXT_SECONDARY
            icon = Icons.get(self._icon_name, color=color, size=18)
            self.setIcon(icon)
            self.setIconSize(QSize(18, 18))

    def set_variant(self, variant: str):
        """Change button variant."""
        self._variant = variant
        self._init_style()

    def set_icon(self, icon_name: str):
        """Set or change icon."""
        self._icon_name = icon_name
        c = Tokens.colors
        color = c.TEXT_ON_ACCENT if self._variant == "primary" else c.TEXT_SECONDARY
        icon = Icons.get(icon_name, color=color, size=18)
        self.setIcon(icon)


class IconButton(QPushButton):
    """
    Icon-only button for toolbar actions.

    Usage:
        btn = IconButton("settings", tooltip="Settings")
    """

    def __init__(
        self,
        icon_name: str,
        tooltip: str = "",
        size: int = 32,
        color: str = None,
        parent=None
    ):
        super().__init__(parent)

        self._icon_name = icon_name
        self._color = color or Tokens.colors.TEXT_SECONDARY
        self._size = size

        self._init_style()

        if tooltip:
            self.setToolTip(tooltip)

    def _init_style(self):
        """Initialize button styling."""
        c = Tokens.colors
        r = Tokens.radius

        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFixedSize(self._size, self._size)

        # Set icon
        icon = Icons.get(self._icon_name, color=self._color, size=int(self._size * 0.6))
        self.setIcon(icon)
        self.setIconSize(QSize(int(self._size * 0.6), int(self._size * 0.6)))

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                border-radius: {r.SM}px;
                padding: 0;
            }}
            QPushButton:hover {{
                background-color: rgba(0, 0, 0, 0.05);
            }}
            QPushButton:pressed {{
                background-color: rgba(0, 0, 0, 0.08);
            }}
        """)
