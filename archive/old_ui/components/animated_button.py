"""
Animated Button Component
A button with smooth hover and press animations
"""
from PyQt6.QtWidgets import QPushButton, QGraphicsOpacityEffect
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QEvent
from PyQt6.QtGui import QEnterEvent


class AnimatedButton(QPushButton):
    """A styled button with smooth hover and press animations"""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Store original stylesheet for animation blending
        self._hover_scale = 1.0
        self._press_scale = 1.0

        # Animation properties
        self._hover_animation = None
        self._press_animation = None

        # Enable hover events
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

    def enterEvent(self, event: QEnterEvent):
        """Handle mouse enter - subtle scale up"""
        self._animate_hover(True)
        super().enterEvent(event)

    def leaveEvent(self, event: QEvent):
        """Handle mouse leave - scale back to normal"""
        self._animate_hover(False)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        """Handle mouse press - slight scale down"""
        self._animate_press(True)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        """Handle mouse release - scale back"""
        self._animate_press(False)
        super().mouseReleaseEvent(event)

    def _animate_hover(self, entering: bool):
        """Animate hover state with opacity change"""
        # Instead of transform (which Qt doesn't support well),
        # use a subtle opacity change for visual feedback
        if not hasattr(self, '_opacity_effect'):
            self._opacity_effect = QGraphicsOpacityEffect(self)
            self._opacity_effect.setOpacity(1.0)
            self.setGraphicsEffect(self._opacity_effect)

        if self._hover_animation:
            self._hover_animation.stop()

        self._hover_animation = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._hover_animation.setDuration(100)
        self._hover_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        if entering:
            self._hover_animation.setStartValue(self._opacity_effect.opacity())
            self._hover_animation.setEndValue(0.85)
        else:
            self._hover_animation.setStartValue(self._opacity_effect.opacity())
            self._hover_animation.setEndValue(1.0)

        self._hover_animation.start()

    def _animate_press(self, pressing: bool):
        """Animate press state"""
        if not hasattr(self, '_opacity_effect'):
            return

        if self._press_animation:
            self._press_animation.stop()

        self._press_animation = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._press_animation.setDuration(50)
        self._press_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        if pressing:
            self._press_animation.setStartValue(self._opacity_effect.opacity())
            self._press_animation.setEndValue(0.7)
        else:
            self._press_animation.setStartValue(self._opacity_effect.opacity())
            self._press_animation.setEndValue(0.85)  # Return to hover state

        self._press_animation.start()


class PrimaryButton(AnimatedButton):
    """Primary action button with accent color"""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setObjectName("primaryButton")


class SecondaryButton(AnimatedButton):
    """Secondary action button with outline style"""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setObjectName("secondaryButton")


class IconButton(AnimatedButton):
    """Icon-only button for toolbar actions"""

    def __init__(self, icon=None, parent=None):
        super().__init__("", parent)
        self.setObjectName("iconButton")

        if icon:
            self.setIcon(icon)


class DangerButton(AnimatedButton):
    """Danger action button for destructive actions"""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setObjectName("dangerButton")


class SuccessButton(AnimatedButton):
    """Success action button for positive actions"""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setObjectName("successButton")
