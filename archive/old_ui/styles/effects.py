"""
Visual Effects Utilities - 升级版本
提供阴影效果、动画和其他视觉增强
"""
from PyQt6.QtWidgets import QWidget, QGraphicsDropShadowEffect, QGraphicsOpacityEffect
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QAbstractAnimation


def apply_shadow(widget: QWidget,
                 blur_radius: int = 20,
                 offset_x: int = 0,
                 offset_y: int = 4,
                 color: str = "rgba(0, 0, 0, 0.08)"):
    """
    Apply a drop shadow effect to a widget.
    """
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(blur_radius)
    shadow.setOffset(offset_x, offset_y)

    if isinstance(color, str):
        if color.startswith("rgba"):
            parts = color.replace("rgba(", "").replace(")", "").split(",")
            r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
            a = float(parts[3])
            shadow.setColor(QColor(r, g, b, int(a * 255)))
        elif color.startswith("#"):
            shadow.setColor(QColor(color))
        else:
            shadow.setColor(QColor(color))
    else:
        shadow.setColor(color)

    widget.setGraphicsEffect(shadow)
    return shadow


def apply_card_shadow(widget: QWidget, intensity: str = "normal"):
    """Apply standard card shadow effect with different intensities"""
    shadows = {
        "subtle": ("rgba(0, 0, 0, 0.05)", 10, 2),
        "normal": ("rgba(0, 0, 0, 0.08)", 20, 4),
        "elevated": ("rgba(0, 0, 0, 0.12)", 30, 8),
        "floating": ("rgba(0, 0, 0, 0.15)", 40, 12),
    }
    color, blur, offset = shadows.get(intensity, shadows["normal"])
    return apply_shadow(widget, blur_radius=blur, offset_y=offset, color=color)


def apply_elevated_shadow(widget: QWidget):
    """Apply elevated/hover shadow effect"""
    return apply_card_shadow(widget, "elevated")


def apply_subtle_shadow(widget: QWidget):
    """Apply very subtle shadow effect"""
    return apply_card_shadow(widget, "subtle")


class AnimatedShadowEffect(QGraphicsDropShadowEffect):
    """可动画的阴影效果"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._anim = None
        self._setup_animation()
    
    def _setup_animation(self):
        self._anim = QPropertyAnimation(self, b"blurRadius")
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def animate_to(self, blur_radius: int, duration: int = 200):
        """动画过渡到指定模糊半径"""
        self._anim.stop()
        self._anim.setDuration(duration)
        self._anim.setStartValue(self.blurRadius())
        self._anim.setEndValue(blur_radius)
        self._anim.start()
    
    def elevate(self):
        """提升阴影（悬停效果）"""
        self.animate_to(35)
        self.setOffset(0, 8)
    
    def reset(self):
        """恢复默认阴影"""
        self.animate_to(20)
        self.setOffset(0, 4)


class FadeAnimation:
    """淡入淡出动画辅助类"""
    
    def __init__(self, widget: QWidget, duration: int = 300):
        self.widget = widget
        self.duration = duration
        self._opacity_effect = QGraphicsOpacityEffect(widget)
        self._opacity_effect.setOpacity(1.0)
        widget.setGraphicsEffect(self._opacity_effect)
        
        self._anim = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._anim.setDuration(duration)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
    
    def fade_in(self, on_finished=None):
        """淡入"""
        self._anim.stop()
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        if on_finished:
            self._anim.finished.connect(on_finished)
        self._anim.start()
    
    def fade_out(self, on_finished=None):
        """淡出"""
        self._anim.stop()
        self._anim.setStartValue(1.0)
        self._anim.setEndValue(0.0)
        if on_finished:
            self._anim.finished.connect(on_finished)
        self._anim.start()
    
    def set_opacity(self, value: float):
        """设置透明度"""
        self._opacity_effect.setOpacity(value)


class ScaleAnimation:
    """缩放动画辅助类"""
    
    def __init__(self, widget: QWidget, duration: int = 200):
        self.widget = widget
        self.duration = duration
        
        self._anim = QPropertyAnimation(widget, b"geometry")
        self._anim.setDuration(duration)
        self._anim.setEasingCurve(QEasingCurve.Type.OutBack)
    
    def scale_to(self, scale: float, center: bool = True):
        """缩放到指定比例"""
        orig_geo = self.widget.geometry()
        
        if center:
            new_width = int(orig_geo.width() * scale)
            new_height = int(orig_geo.height() * scale)
            new_x = orig_geo.x() - (new_width - orig_geo.width()) // 2
            new_y = orig_geo.y() - (new_height - orig_geo.height()) // 2
            new_geo = orig_geo.__class__(new_x, new_y, new_width, new_height)
        else:
            new_geo = orig_geo
            new_geo.setWidth(int(orig_geo.width() * scale))
            new_geo.setHeight(int(orig_geo.height() * scale))
        
        self._anim.stop()
        self._anim.setStartValue(orig_geo)
        self._anim.setEndValue(new_geo)
        self._anim.start()
    
    def pulse(self):
        """脉冲动画效果"""
        # 先放大再恢复
        orig_geo = self.widget.geometry()
        scaled_geo = orig_geo.__class__(orig_geo)
        scaled_geo.setWidth(int(orig_geo.width() * 1.05))
        scaled_geo.setHeight(int(orig_geo.height() * 1.05))
        scaled_geo.moveCenter(orig_geo.center())
        
        self._anim.stop()
        self._anim.setStartValue(orig_geo)
        self._anim.setEndValue(scaled_geo)
        self._anim.finished.connect(lambda: self._anim.setStartValue(scaled_geo) or self._anim.setEndValue(orig_geo) or self._anim.start())
        self._anim.start()


class ShadowFrame:
    """Mixin class that adds shadow to a QFrame"""

    _shadow_effect = None

    def apply_shadow_effect(self, elevated: bool = False):
        """Apply or update shadow effect"""
        if elevated:
            self._shadow_effect = apply_elevated_shadow(self)
        else:
            self._shadow_effect = apply_card_shadow(self)

    def remove_shadow_effect(self):
        """Remove shadow effect"""
        self.setGraphicsEffect(None)
        self._shadow_effect = None
    
    def animate_shadow(self, elevated: bool = False):
        """动画切换阴影效果"""
        if isinstance(self._shadow_effect, AnimatedShadowEffect):
            if elevated:
                self._shadow_effect.elevate()
            else:
                self._shadow_effect.reset()


def create_hover_shadow(widget: QWidget):
    """为组件创建悬停阴影效果"""
    shadow = AnimatedShadowEffect(widget)
    widget.setGraphicsEffect(shadow)
    return shadow
