# BannerMessage Component Documentation

## Overview

The `BannerMessage` component is a dismissible banner with a left accent border, designed according to the Japanese-Swiss design system principles.

**File Location**: `/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/components/banner_message.py`

---

## Design Specifications

### Visual Design

```
┌────────────────────────────────────────────────────────────┐
│█   引典 - 专注于古籍文献智能分析 • Developed with ❤ by 引典团队  [×] │
└────────────────────────────────────────────────────────────┘
 4px red accent border
```

- **Border**: 1px solid #000000 (black)
- **Left Border Accent**: 4px solid #DC2626 (red)
- **Background**: #FFFFFF (white)
- **Border Radius**: 0px (sharp corners - Japanese-Swiss style)
- **Padding**: 20px top/bottom, 24px right, 28px left (extra for accent)

### Typography

- **Font Family**: Sora (from `ui.styles.fonts`)
- **Font Size**: 14px
- **Font Weight**: 400 (normal)
- **Text Color**: #000000 (black)

### Close Button

- **Size**: 24x24px (adequate touch target)
- **Icon**: × symbol (20px font size)
- **Color**: #999999 (muted gray)
- **Hover Color**: #000000 (black)
- **Pressed Color**: #DC2626 (red)

---

## Component Variants

### 1. Default Banner (Red Accent)
```python
from ui.components.banner_message import BannerMessage

banner = BannerMessage(
    message="引典 - 专注于古籍文献智能分析 • Developed with ❤ by 引典团队"
)
```
- **Accent Color**: #DC2626 (red)
- **Use Case**: Brand messaging, announcements

### 2. InfoBanner (Blue Accent)
```python
from ui.components.banner_message import InfoBanner

banner = InfoBanner(message="New features available!")
```
- **Accent Color**: #3B82F6 (blue)
- **Use Case**: Informational messages

### 3. SuccessBanner (Green Accent)
```python
from ui.components.banner_message import SuccessBanner

banner = SuccessBanner(message="Operation completed successfully!")
```
- **Accent Color**: #22C55E (green)
- **Use Case**: Success confirmations

### 4. WarningBanner (Orange Accent)
```python
from ui.components.banner_message import WarningBanner

banner = WarningBanner(message="Please review your settings")
```
- **Accent Color**: #F59E0B (orange)
- **Use Case**: Warnings, cautions

### 5. DangerBanner (Red Accent)
```python
from ui.components.banner_message import DangerBanner

banner = DangerBanner(message="Critical error occurred")
```
- **Accent Color**: #EF4444 (danger red)
- **Use Case**: Errors, critical alerts

---

## API Reference

### Constructor

```python
BannerMessage(
    message: str = "引典 - 专注于古籍文献智能分析 • Developed with ❤ by 引典团队",
    parent: QWidget = None
)
```

**Parameters**:
- `message` (str): The text to display in the banner
- `parent` (QWidget): Parent widget (optional)

### Methods

#### `show()`
Display the banner with fade-in animation.

```python
banner.show()
```

#### `hide()`
Hide the banner immediately without animation.

```python
banner.hide()
```

#### `set_message(text: str)`
Change the banner message text dynamically.

```python
banner.set_message("New announcement!")
```

#### `get_message() -> str`
Get the current message text.

```python
current_message = banner.get_message()
```

### Signals

#### `closed`
Emitted when the banner is dismissed by the user (clicked X button).

```python
banner.closed.connect(on_banner_closed)

def on_banner_closed():
    print("Banner was closed")
```

---

## Usage Examples

### Basic Usage

```python
from PyQt6.QtWidgets import QMainWindow, QVBoxLayout, QWidget
from ui.components.banner_message import BannerMessage

class MyWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Create banner
        self.banner = BannerMessage(parent=self)
        self.banner.closed.connect(self.on_banner_closed)

        # Add to layout
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(self.banner)
        self.setCentralWidget(central)

    def on_banner_closed(self):
        print("User dismissed the banner")
```

### Dynamic Message Updates

```python
# Change message based on application state
if upload_complete:
    banner.set_message("Upload successful! Processing files...")
else:
    banner.set_message("Waiting for file upload...")
```

### Programmatic Show/Hide

```python
# Show banner when needed
banner.show()  # Fades in smoothly

# Hide banner later
banner.hide()  # Hides immediately
```

### Multiple Banners

```python
from ui.components.banner_message import (
    InfoBanner,
    SuccessBanner,
    WarningBanner
)

# Stack multiple banners
layout.addWidget(InfoBanner("Info message"))
layout.addWidget(SuccessBanner("Success!"))
layout.addWidget(WarningBanner("Warning!"))
```

---

## Accessibility Features

### Keyboard Navigation
- Close button is keyboard-focusable
- Tab key navigates to close button
- Enter/Space keys activate close button

### Screen Reader Support
- QLabel used for message text (screen reader compatible)
- Close button has semantic meaning

### Visual Accessibility
- High contrast: Black text (#000000) on white background (#FFFFFF)
- Adequate text size: 14px minimum
- Clear visual hierarchy with accent border
- Touch-friendly close button: 24x24px minimum

### Color Contrast Ratios
- Text/Background: 21:1 (WCAG AAA)
- Accent/Background: 4.5:1 (WCAG AA)

---

## Performance Considerations

### Optimizations
1. **Hardware-accelerated animations**: Uses QPropertyAnimation for smooth GPU-accelerated fades
2. **Minimal repaints**: Only repaints on show/hide/close events
3. **Efficient event handling**: Direct signal/slot connections
4. **Memory management**: Proper parent-child relationships prevent leaks

### Animation Performance
- **Fade In/Out Duration**: 200ms
- **Easing Curve**: InOutCubic (smooth, natural feel)
- **FPS Target**: 60fps on modern hardware

---

## Testing

### Manual Testing
Run the demo script:

```bash
cd /Users/lizhouyuan/PycharmProjects/深度學習/17\ 文本引文自动匹配/software
python test_banner.py
```

### Test Checklist
- [ ] Banner displays with correct styling
- [ ] Left accent border is 4px and correct color
- [ ] Close button hover state changes color
- [ ] Close button click dismisses banner
- [ ] `closed` signal is emitted on dismiss
- [ ] `show()` animates fade in smoothly
- [ ] `set_message()` updates text correctly
- [ ] All banner variants (Info, Success, Warning, Danger) display correct colors
- [ ] Banner is keyboard accessible (Tab to close button, Enter to close)
- [ ] Text is readable at various window sizes
- [ ] Banner doesn't cause layout issues when added/removed

### Unit Test Structure
```python
import pytest
from PyQt6.QtWidgets import QApplication
from ui.components.banner_message import BannerMessage

@pytest.fixture
def banner(qtbot):
    widget = BannerMessage()
    qtbot.addWidget(widget)
    return widget

def test_message_updates(banner):
    banner.set_message("New message")
    assert banner.get_message() == "New message"

def test_close_signal(banner, qtbot):
    with qtbot.waitSignal(banner.closed, timeout=1000):
        banner.close_button.click()

def test_fade_in_animation(banner, qtbot):
    banner.show()
    qtbot.wait(250)  # Wait for animation
    assert banner.isVisible()
```

---

## Integration Guide

### Adding to Main Window

```python
# In ui/main_window_simple.py
from ui.components.banner_message import BannerMessage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Add banner to top of layout
        self.banner = BannerMessage(parent=self)
        self.banner.closed.connect(self._on_banner_closed)

        # Insert at top of main layout
        self.main_layout.insertWidget(0, self.banner)
```

### Conditional Display

```python
# Show banner only on first launch
from core.settings import Settings

settings = Settings()
if settings.is_first_launch():
    self.banner.show()
    settings.mark_first_launch_complete()
```

### Banner Queue System

```python
from collections import deque

class BannerQueue:
    def __init__(self, banner_widget):
        self.banner = banner_widget
        self.queue = deque()
        self.banner.closed.connect(self._show_next)

    def add_message(self, message):
        self.queue.append(message)
        if not self.banner.isVisible():
            self._show_next()

    def _show_next(self):
        if self.queue:
            message = self.queue.popleft()
            self.banner.set_message(message)
            self.banner.show()
```

---

## Styling Customization

### Custom Colors

```python
# Extend BannerMessage for custom accent color
class CustomBanner(BannerMessage):
    def _apply_styles(self):
        super()._apply_styles()
        colors = self._theme.colors

        # Custom purple accent
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {colors.get('bg-card', '#FFFFFF')};
                border: 1px solid {colors.get('border-strong', '#000000')};
                border-left: 4px solid #8B5CF6;  /* Purple */
                border-radius: 0px;
            }}
        """)
```

### Dark Mode Support
The component automatically adapts to theme changes through `ThemeManager`:

```python
from ui.styles.theme_manager import ThemeManager, Theme

theme = ThemeManager()
theme.set_theme(Theme.DARK)  # Banner updates automatically
```

---

## Troubleshooting

### Banner Not Displaying
**Problem**: Banner is added to layout but not visible

**Solutions**:
1. Check if `show()` is called: `banner.show()`
2. Verify parent layout: `layout.addWidget(banner)`
3. Check layout stretch: Banner might be squashed by other widgets

### Animation Not Smooth
**Problem**: Fade in/out is choppy

**Solutions**:
1. Check GPU acceleration is enabled
2. Reduce animation duration
3. Verify no blocking operations during animation

### Text Overflow
**Problem**: Long text is cut off

**Solutions**:
1. Enable word wrap: `message_label.setWordWrap(True)` (already enabled)
2. Set maximum width: `banner.setMaximumWidth(800)`
3. Use shorter messages or multi-line text

### Close Button Not Clickable
**Problem**: Close button doesn't respond

**Solutions**:
1. Check if button is enabled: `close_button.setEnabled(True)`
2. Verify signal connection: `close_button.clicked.connect(...)`
3. Check z-index/stacking order

---

## File Structure

```
software/
├── ui/
│   ├── components/
│   │   ├── __init__.py           # Exports BannerMessage
│   │   └── banner_message.py     # Main component
│   └── styles/
│       ├── fonts.py               # Font utilities
│       └── theme_manager.py      # Color palette
├── test_banner.py                 # Demo/test script
└── BANNER_COMPONENT.md           # This file
```

---

## Credits

- **Design System**: Japanese-Swiss Design
- **Font**: Sora (Google Fonts)
- **Framework**: PyQt6
- **Component Type**: QFrame-based custom widget
- **Animation**: QPropertyAnimation with QGraphicsOpacityEffect

---

## Version History

### v1.0.0 (2026-02-05)
- Initial implementation
- 5 banner variants (Default, Info, Success, Warning, Danger)
- Fade in/out animations
- Keyboard accessibility
- Full theme support
- Comprehensive documentation

---

## Future Enhancements

### Planned Features
- [ ] Auto-dismiss after timeout
- [ ] Stacking/queue management
- [ ] Action buttons inside banner
- [ ] Progress indicator variant
- [ ] Slide-in animation option
- [ ] Persistent dismissal (don't show again)
- [ ] Icon support (left side)
- [ ] Multi-line message support
- [ ] Expandable detail section

### Considerations
- Keep component lightweight
- Maintain sharp corner aesthetic
- Preserve accessibility features
- Ensure smooth animations
