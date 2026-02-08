# Animation Implementation Guide

This guide provides code examples and technical details for all hover animations in the Japanese-Swiss design system.

---

## Table of Contents

1. [NavigationRail - Color + Scale](#1-navigationrail---color--scale)
2. [UploadCard - Border + Shadow](#2-uploadcard---border--shadow)
3. [ProjectCard - Border + Background](#3-projectcard---border--background)
4. [HistoryCard - Border + Background + Elevation](#4-historycard---border--background--elevation)
5. [BannerMessage - Fade In/Out](#5-bannermessage---fade-inout)
6. [Testing](#testing)

---

## 1. NavigationRail - Color + Scale

### File: `ui/components/navigation_rail.py`

### Animation Details
- **Color Transition**: #999999 → #FAFAFA (gray to white)
- **Scale Effect**: 1.0 → 1.05 (5% size increase)
- **Duration**: 200ms
- **Easing**: OutCubic

### Code Implementation

```python
from PyQt6.QtCore import QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QColor

class NavButton(QPushButton):
    def __init__(self, icon_text: str, active: bool = False, parent=None):
        super().__init__(parent)
        self._current_scale = 1.0
        self._setup_animations()

    def _setup_animations(self):
        """Setup hover animations"""
        # Color animation
        self.color_anim = QVariantAnimation(self)
        self.color_anim.setDuration(200)
        self.color_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.color_anim.valueChanged.connect(self._update_color)

        # Scale animation
        self.scale_anim = QVariantAnimation(self)
        self.scale_anim.setDuration(200)
        self.scale_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.scale_anim.valueChanged.connect(self._update_scale)

    def _update_color(self, color: QColor):
        """Update button color during animation"""
        if not self._active:
            self.setStyleSheet(f"""
                NavButton {{
                    background-color: rgba(255, 255, 255,
                        {0.05 if color.alpha() < 128 else 0.1});
                    border: none;
                    color: {color.name()};
                    font-size: 18px;
                }}
            """)

    def _update_scale(self, scale: float):
        """Update button scale during animation"""
        self._current_scale = scale
        font = self.font()
        font.setPointSize(int(18 * scale))
        self.setFont(font)

    def enterEvent(self, event):
        """Handle mouse enter with animations"""
        if not self._active:
            # Animate color from gray to white
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor("#999999"))
            self.color_anim.setEndValue(QColor("#FAFAFA"))
            self.color_anim.start()

            # Animate scale from 1.0 to 1.05
            self.scale_anim.stop()
            self.scale_anim.setStartValue(1.0)
            self.scale_anim.setEndValue(1.05)
            self.scale_anim.start()

        super().enterEvent(event)

    def leaveEvent(self, event):
        """Handle mouse leave with animations"""
        if not self._active:
            # Animate color back to gray
            self.color_anim.stop()
            self.color_anim.setStartValue(QColor("#FAFAFA"))
            self.color_anim.setEndValue(QColor("#999999"))
            self.color_anim.start()

            # Animate scale back to 1.0
            self.scale_anim.stop()
            self.scale_anim.setStartValue(self._current_scale)
            self.scale_anim.setEndValue(1.0)
            self.scale_anim.start()

        super().leaveEvent(event)
```

### Visual Effect
The navigation button text brightens and slightly enlarges on hover, creating a subtle "pop" effect that makes the interface feel responsive.

---

## 2. UploadCard - Border + Shadow

### File: `ui/components/upload_card.py`

### Animation Details
- **Border Color**: #E5E5E5 → Accent Color (#DC2626 red or #3B82F6 blue)
- **Shadow**: Transparent → rgba(220, 38, 38, 150)
- **Shadow Blur**: 0px → 15px
- **Duration**: 300ms
- **Easing**: OutCubic

### Code Implementation

```python
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtCore import QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QColor

class UploadCard(QFrame):
    def __init__(self, accent_color: str = "#DC2626", parent=None):
        super().__init__(parent)
        self.accent_color = accent_color
        self._is_hovered = False
        self._setup_animations()

    def _setup_animations(self):
        """Setup hover animations"""
        # Border color animation
        self.border_anim = QVariantAnimation(self)
        self.border_anim.setDuration(300)
        self.border_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.border_anim.valueChanged.connect(self._update_border_color)

        # Shadow effect for hover
        self.shadow_effect = QGraphicsDropShadowEffect(self)
        self.shadow_effect.setBlurRadius(0)
        self.shadow_effect.setColor(QColor(220, 38, 38, 0))  # Transparent
        self.shadow_effect.setOffset(0, 2)
        self.setGraphicsEffect(self.shadow_effect)

        # Shadow animation
        self.shadow_anim = QVariantAnimation(self)
        self.shadow_anim.setDuration(300)
        self.shadow_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.shadow_anim.valueChanged.connect(self._update_shadow)

    def _update_border_color(self, color: QColor):
        """Update border color during animation"""
        self.setStyleSheet(f"""
            UploadCard {{
                background-color: #FFFFFF;
                border: 1px solid {color.name()};
                border-radius: 0px;
            }}
        """)

    def _update_shadow(self, alpha: int):
        """Update shadow opacity during animation"""
        color = QColor(220, 38, 38, alpha)
        self.shadow_effect.setColor(color)
        self.shadow_effect.setBlurRadius(alpha / 10)  # Max blur ~15px

    def enterEvent(self, event):
        """Handle mouse enter with border and shadow animation"""
        if not self._is_hovered:
            self._is_hovered = True

            # Animate border from gray to accent red
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor("#E5E5E5"))
            self.border_anim.setEndValue(QColor(self.accent_color))
            self.border_anim.start()

            # Animate shadow from transparent to visible
            self.shadow_anim.stop()
            self.shadow_anim.setStartValue(0)
            self.shadow_anim.setEndValue(150)  # Alpha value
            self.shadow_anim.start()

        super().enterEvent(event)

    def leaveEvent(self, event):
        """Handle mouse leave with border and shadow animation"""
        if self._is_hovered:
            self._is_hovered = False

            # Animate border back to gray
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor(self.accent_color))
            self.border_anim.setEndValue(QColor("#E5E5E5"))
            self.border_anim.start()

            # Animate shadow back to transparent
            self.shadow_anim.stop()
            self.shadow_anim.setStartValue(150)
            self.shadow_anim.setEndValue(0)
            self.shadow_anim.start()

        super().leaveEvent(event)
```

### Visual Effect
The card's border changes from neutral gray to accent color while a subtle shadow appears beneath it, creating a sense of elevation and focus.

---

## 3. ProjectCard - Border + Background

### File: `ui/pages/projects_page.py`

### Animation Details
- **Border Color**: #E5E5E5 → #DC2626 (red)
- **Background Color**: #FFFFFF → #FAFAFA
- **Duration**: 200ms
- **Easing**: OutCubic

### Code Implementation

```python
from PyQt6.QtCore import QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QColor

class ProjectCard(QFrame):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self._is_hovered = False
        self._setup_animations()

    def _setup_animations(self):
        """Setup hover animations"""
        # Border color animation
        self.border_anim = QVariantAnimation(self)
        self.border_anim.setDuration(200)
        self.border_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.border_anim.valueChanged.connect(self._update_border_color)

        # Background color animation
        self.bg_anim = QVariantAnimation(self)
        self.bg_anim.setDuration(200)
        self.bg_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.bg_anim.valueChanged.connect(self._update_background_color)

    def _update_border_color(self, color: QColor):
        """Update border color during animation"""
        bg_color = QColor("#FAFAFA") if self._is_hovered else QColor("#FFFFFF")
        self.setStyleSheet(f"""
            QFrame#projectCard {{
                background-color: {bg_color.name()};
                border: 1px solid {color.name()};
                border-radius: 0px;
            }}
        """)

    def _update_background_color(self, color: QColor):
        """Update background color during animation"""
        border_color = (QColor("#DC2626") if self._is_hovered
                       else QColor("#E5E5E5"))
        self.setStyleSheet(f"""
            QFrame#projectCard {{
                background-color: {color.name()};
                border: 1px solid {border_color.name()};
                border-radius: 0px;
            }}
        """)

    def enterEvent(self, event):
        """Handle mouse enter with animations"""
        if not self._is_hovered:
            self._is_hovered = True

            # Animate border from gray to red
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor("#E5E5E5"))
            self.border_anim.setEndValue(QColor("#DC2626"))
            self.border_anim.start()

            # Animate background from white to light gray
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor("#FFFFFF"))
            self.bg_anim.setEndValue(QColor("#FAFAFA"))
            self.bg_anim.start()

        super().enterEvent(event)

    def leaveEvent(self, event):
        """Handle mouse leave with animations"""
        if self._is_hovered:
            self._is_hovered = False

            # Animate border back to gray
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor("#DC2626"))
            self.border_anim.setEndValue(QColor("#E5E5E5"))
            self.border_anim.start()

            # Animate background back to white
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor("#FAFAFA"))
            self.bg_anim.setEndValue(QColor("#FFFFFF"))
            self.bg_anim.start()

        super().leaveEvent(event)
```

### Visual Effect
The project card highlights with a red border and slightly darkened background, clearly indicating it's interactive and ready to be clicked.

---

## 4. HistoryCard - Border + Background + Elevation

### File: `ui/pages/history_page.py`

### Animation Details
- **Border Color**: #E5E5E5 → #3B82F6 (blue)
- **Background Color**: #FFFFFF → #F8FAFC
- **Shadow**: Transparent → rgba(59, 130, 246, 150) with blue tint
- **Shadow Blur**: 0px → 12px
- **Duration**: 200ms
- **Easing**: OutCubic

### Code Implementation

```python
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtCore import QVariantAnimation, QEasingCurve
from PyQt6.QtGui import QColor

class HistoryCard(QFrame):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self._is_hovered = False
        self._setup_animations()

    def _setup_animations(self):
        """Setup hover animations"""
        # Border color animation
        self.border_anim = QVariantAnimation(self)
        self.border_anim.setDuration(200)
        self.border_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.border_anim.valueChanged.connect(self._update_border_color)

        # Background color animation
        self.bg_anim = QVariantAnimation(self)
        self.bg_anim.setDuration(200)
        self.bg_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.bg_anim.valueChanged.connect(self._update_background_color)

        # Shadow effect for elevation (blue tinted)
        self.shadow_effect = QGraphicsDropShadowEffect(self)
        self.shadow_effect.setBlurRadius(0)
        self.shadow_effect.setColor(QColor(59, 130, 246, 0))  # Blue, transparent
        self.shadow_effect.setOffset(0, 2)
        self.setGraphicsEffect(self.shadow_effect)

        # Shadow animation
        self.shadow_anim = QVariantAnimation(self)
        self.shadow_anim.setDuration(200)
        self.shadow_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.shadow_anim.valueChanged.connect(self._update_shadow)

    def _update_border_color(self, color: QColor):
        """Update border color during animation"""
        bg_color = QColor("#F8FAFC") if self._is_hovered else QColor("#FFFFFF")
        self.setStyleSheet(f"""
            QFrame#historyCard {{
                background-color: {bg_color.name()};
                border: 1px solid {color.name()};
                border-radius: 0px;
            }}
        """)

    def _update_background_color(self, color: QColor):
        """Update background color during animation"""
        border_color = (QColor("#3B82F6") if self._is_hovered
                       else QColor("#E5E5E5"))
        self.setStyleSheet(f"""
            QFrame#historyCard {{
                background-color: {color.name()};
                border: 1px solid {border_color.name()};
                border-radius: 0px;
            }}
        """)

    def _update_shadow(self, alpha: int):
        """Update shadow opacity during animation (elevation effect)"""
        color = QColor(59, 130, 246, alpha)  # Blue shadow
        self.shadow_effect.setColor(color)
        self.shadow_effect.setBlurRadius(alpha / 12)  # Max blur ~12px

    def enterEvent(self, event):
        """Handle mouse enter with animations"""
        if not self._is_hovered:
            self._is_hovered = True

            # Animate border from gray to blue
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor("#E5E5E5"))
            self.border_anim.setEndValue(QColor("#3B82F6"))
            self.border_anim.start()

            # Animate background from white to light blue
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor("#FFFFFF"))
            self.bg_anim.setEndValue(QColor("#F8FAFC"))
            self.bg_anim.start()

            # Animate shadow for elevation effect
            self.shadow_anim.stop()
            self.shadow_anim.setStartValue(0)
            self.shadow_anim.setEndValue(150)  # Alpha value
            self.shadow_anim.start()

        super().enterEvent(event)

    def leaveEvent(self, event):
        """Handle mouse leave with animations"""
        if self._is_hovered:
            self._is_hovered = False

            # Animate border back to gray
            self.border_anim.stop()
            self.border_anim.setStartValue(QColor("#3B82F6"))
            self.border_anim.setEndValue(QColor("#E5E5E5"))
            self.border_anim.start()

            # Animate background back to white
            self.bg_anim.stop()
            self.bg_anim.setStartValue(QColor("#F8FAFC"))
            self.bg_anim.setEndValue(QColor("#FFFFFF"))
            self.bg_anim.start()

            # Animate shadow back to transparent
            self.shadow_anim.stop()
            self.shadow_anim.setStartValue(150)
            self.shadow_anim.setEndValue(0)
            self.shadow_anim.start()

        super().leaveEvent(event)
```

### Visual Effect
The history card lifts with a blue accent border, light blue background, and subtle blue-tinted shadow, distinguishing it from project cards while maintaining visual consistency.

---

## 5. BannerMessage - Fade In/Out

### File: `ui/components/banner_message.py`

### Animation Details
- **Fade In**: Opacity 0.0 → 1.0
- **Fade Out**: Opacity 1.0 → 0.0
- **Duration**: 200ms
- **Easing**: InOutCubic

### Code Implementation

```python
from PyQt6.QtWidgets import QGraphicsOpacityEffect
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve

class BannerMessage(QFrame):
    def __init__(self, message: str = "", parent=None):
        super().__init__(parent)
        self._setup_opacity_effect()

    def _setup_opacity_effect(self):
        """Setup opacity effect for fade animations"""
        self._opacity_effect = QGraphicsOpacityEffect(self)
        self._opacity_effect.setOpacity(1.0)
        self.setGraphicsEffect(self._opacity_effect)

    def _fade_out(self):
        """Animate banner fade out"""
        self._animation = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._animation.setDuration(200)
        self._animation.setStartValue(1.0)
        self._animation.setEndValue(0.0)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.finished.connect(self._on_fade_out_finished)
        self._animation.start()

    def _fade_in(self):
        """Animate banner fade in"""
        self._animation = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._animation.setDuration(200)
        self._animation.setStartValue(0.0)
        self._animation.setEndValue(1.0)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.start()

    def _on_fade_out_finished(self):
        """Called when fade out animation completes"""
        self._is_visible = False
        self.hide()
        self.closed.emit()

    def show(self):
        """Show the banner with fade in animation"""
        if not self._is_visible:
            self._is_visible = True
            super().show()
            self._fade_in()
        else:
            super().show()
```

### Visual Effect
Banners smoothly appear when shown and gracefully fade away when dismissed, providing a polished user experience for notifications.

---

## Testing

### Manual Testing

Run the test script:
```bash
python test_animations.py
```

### Checklist

- [ ] All animations start smoothly on hover
- [ ] All animations reverse smoothly on unhover
- [ ] No stuttering or lag during animations
- [ ] Colors transition smoothly (no banding)
- [ ] Shadows appear/disappear without flicker
- [ ] Multiple simultaneous animations work correctly
- [ ] Rapid hover/unhover doesn't cause glitches
- [ ] Click during animation doesn't break functionality
- [ ] Keyboard navigation unaffected by animations

### Performance Testing

Monitor performance during animations:
```python
# Add to test script for profiling
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Run animation test...

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumtime')
stats.print_stats(20)  # Top 20 functions
```

Expected results:
- CPU usage: < 5% during animation
- Frame rate: ~60fps (check via Qt's profiler)
- Memory: No leaks after repeated hovers

---

## Troubleshooting

### Animation Not Smooth

**Problem**: Animation stutters or lags
**Solution**:
```python
# Ensure QApplication is using hardware acceleration
app = QApplication(sys.argv)
app.setAttribute(Qt.ApplicationAttribute.AA_UseOpenGLES)
```

### Colors Not Transitioning

**Problem**: Colors jump instead of transitioning
**Solution**: Verify QVariantAnimation is connected to update method:
```python
self.color_anim.valueChanged.connect(self._update_color)
```

### Shadow Not Appearing

**Problem**: Shadow effect not visible
**Solution**: Check that QGraphicsDropShadowEffect is set:
```python
self.setGraphicsEffect(self.shadow_effect)
```

### Animation Doesn't Reverse

**Problem**: Animation only works on hover, not on leave
**Solution**: Implement both `enterEvent` and `leaveEvent`:
```python
def enterEvent(self, event):
    # Start animation
    super().enterEvent(event)

def leaveEvent(self, event):
    # Reverse animation
    super().leaveEvent(event)
```

---

## Best Practices

1. **Always call super()**: Ensure parent class event handlers are called
2. **Stop before start**: Call `animation.stop()` before starting new animation
3. **Use state variables**: Track hover state to prevent duplicate animations
4. **Test on target platforms**: Verify animations on macOS, Windows, Linux
5. **Respect user preferences**: Consider implementing "reduce motion" support
6. **Keep it subtle**: Japanese-Swiss design favors minimalism over flashiness
7. **Consistent timing**: Use similar durations for related components
8. **Hardware acceleration**: Leverage Qt's GPU rendering for smooth animations

---

**Last Updated**: 2026-02-05
**Author**: Claude Code (Sonnet 4.5)
