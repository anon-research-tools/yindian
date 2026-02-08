# 引典 v2 开发者文档

> **Technical Documentation for Japanese-Swiss Design System Implementation**
>
> 面向开发者的 v2 界面架构和扩展指南

---

## 目录

- [架构概览](#架构概览)
- [组件 API](#组件-api)
- [样式系统](#样式系统)
- [扩展指南](#扩展指南)
- [测试指南](#测试指南)
- [故障排查](#故障排查)

---

## 架构概览

### 项目结构

```
ui/
├── main_window_v2.py           # 主窗口入口
├── components/                 # 可复用组件
│   ├── navigation_rail.py      # 导航栏
│   ├── upload_card.py          # 文件上传卡片
│   └── banner_message.py       # 横幅消息
├── pages/                      # 页面组件
│   ├── projects_page.py        # 项目管理页面
│   └── history_page.py         # 历史记录页面
└── styles/                     # 样式系统
    ├── theme_manager.py        # 主题管理器
    └── fonts.py                # 字体系统
```

### 设计原则

**Japanese-Swiss Design System** 核心原则：

1. **极简主义** (Minimalism)
   - 去除装饰性元素
   - 强调功能性
   - 留白的有效使用

2. **几何精确** (Geometric Precision)
   - 严格的网格系统
   - 尖锐的边角（0px border-radius）
   - 精确的间距（4px 基础单位）

3. **排版优先** (Typography-First)
   - Sora 字体用于 UI 文本
   - IBM Plex Mono 用于数据显示
   - 清晰的层次结构

4. **克制的色彩** (Restrained Color)
   - 黑白灰为主色调
   - 红色作为强调色（#DC2626）
   - 蓝色用于信息提示（#3B82F6）

### 窗口尺寸规范

```
主窗口: 1440px × 900px (minimum)

布局:
┌─────────────────────────────────┐
│ [64px] │ [1376px]               │
│  导航栏 │   内容区                │
│        │                        │
│        │                        │
└─────────────────────────────────┘
```

### 组件层次

```
MainWindow
├── NavigationRail (64px fixed width)
│   ├── Logo (32×32)
│   ├── NavButton × 4 (Home, Projects, History, Settings)
│   ├── Stretch
│   ├── UpgradeButton
│   └── UserAvatar (32×32)
└── QStackedWidget (content area)
    ├── HomePage (index 0)
    │   ├── Title
    │   ├── Subtitle
    │   ├── UploadCard × 2 (Source + Target)
    │   ├── BannerMessage
    │   ├── ActionButtons (Start/Stop)
    │   └── StatusLabel
    ├── ProjectsPage (index 1)
    │   ├── Header (Title + NewButton)
    │   └── ScrollArea
    │       └── ProjectCard × N
    └── HistoryPage (index 2)
        ├── Header (Title + RefreshButton)
        ├── FilterButtons
        └── ScrollArea
            └── HistoryCard × N
```

### 信号流

```
User Action → Component Signal → MainWindow Handler → Business Logic

Example: 文件上传流程
1. User drags PDF → UploadCard.dropEvent()
2. UploadCard.files_added.emit(paths)
3. MainWindow._on_source_files(paths)
4. ProcessingPipeline.add_document()
5. Update UI status
```

### 状态管理

主窗口维护以下状态：

```python
class MainWindow:
    current_project: Project          # 当前项目
    _thread: ProcessingThread         # 处理线程
    _is_processing: bool              # 是否正在处理
    theme_manager: ThemeManager       # 主题管理器
```

状态变化触发 UI 更新：
- `_is_processing` → 切换按钮显示（开始/停止）
- `current_project` → 更新项目信息显示
- 文件列表变化 → 更新卡片状态和计数

---

## 组件 API

### NavigationRail

**位置**：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/components/navigation_rail.py`

#### 属性

```python
class NavigationRail(QWidget):
    # Signals
    page_changed = pyqtSignal(str)  # Emitted when navigation changes

    # State
    nav_buttons: Dict[str, NavButton]
    _current_page: str
```

#### API

```python
# 设置活跃页面
rail.set_active_page('home')  # 'home', 'projects', 'history', 'settings'

# 监听页面变化
rail.page_changed.connect(lambda page: print(f"Navigated to {page}"))
```

#### 导航按钮规范

```python
NavButton:
    Size: 40×40 px
    Icon: 18px emoji
    Active state: #FAFAFA (white)
    Inactive state: #999999 (gray)
    Hover: rgba(255, 255, 255, 0.1) background
```

#### 扩展：添加新导航项

```python
# 在 _init_ui() 方法中添加
new_btn = NavButton("📊", active=False)
new_btn.clicked.connect(lambda: self._on_nav_click('analytics'))
new_btn.setToolTip("数据分析")
self.nav_buttons['analytics'] = new_btn
nav_layout.addWidget(new_btn, 0, Qt.AlignmentFlag.AlignHCenter)
```

### UploadCard

**位置**：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/components/upload_card.py`

#### 属性

```python
class UploadCard(QFrame):
    # Signals
    files_added = pyqtSignal(list)        # Emitted when files are added
    file_count_changed = pyqtSignal(int)  # Emitted when count changes

    # Props
    card_type: str          # "source" or "target"
    title_en: str           # English label
    title_cn: str           # Chinese title
    subtitle: str           # Bilingual subtitle
    accent_color: str       # Hex color (#DC2626 or #3B82F6)
    footer_text: str        # Attribution text
```

#### API

```python
# 创建卡片
card = UploadCard(
    card_type="source",
    title_en="SOURCE DOCUMENTS",
    title_cn="原典文献",
    subtitle="Original Ancient Texts • 原书",
    accent_color="#DC2626",
    footer_text="Powered by 引典团队"
)

# 监听文件添加
card.files_added.connect(lambda files: print(f"Added: {files}"))

# 获取文件列表
files = card.get_files()  # Returns list of paths

# 清空文件
card.clear_files()

# 获取文件数量
count = card.get_file_count()
```

#### 设计规范

```python
# Card dimensions
Padding: 24px
Gap between sections: 16px

# Header
EN label: IBM Plex Mono 10px #999999
CN title: Sora 24px 600 #000000
Subtitle: Sora 14px 400 accent_color

# Drop zone
Background: #FAFAFA
Border: 2px dashed #E5E5E5
Height: 180px
Icon: 32px
Main text: Sora 14px
Hint: IBM Plex Mono 11px

# States
Default: #FAFAFA bg, dashed border
Hover: #F5F5F5 bg
Drag over: accent_color border
Files added: #F0FDF4 bg, #22C55E border
```

### BannerMessage

**位置**：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/components/banner_message.py`

#### 属性

```python
class BannerMessage(QFrame):
    # Signals
    closed = pyqtSignal()  # Emitted when banner is dismissed
```

#### API

```python
# 创建横幅
banner = BannerMessage("引典 - 专注于古籍文献智能分析")

# 监听关闭
banner.closed.connect(lambda: print("Banner closed"))

# 显示/隐藏（带动画）
banner.show()  # Fade in
banner.hide()  # Immediate hide

# 更改消息
banner.set_message("新消息文本")
message = banner.get_message()
```

#### 变体类型

```python
# 信息横幅（蓝色）
info = InfoBanner("New features available!")

# 成功横幅（绿色）
success = SuccessBanner("Operation completed!")

# 警告横幅（橙色）
warning = WarningBanner("Please review settings")

# 危险横幅（红色）
danger = DangerBanner("Critical error occurred")
```

#### 设计规范

```python
# Layout
Height: auto (content-based)
Padding: 28px 24px 20px 24px (extra left for accent)
Border: 1px solid #000000
Border-left: 4px solid accent_color
Border-radius: 0px

# Typography
Message: Sora 14px 400
Close button: × symbol, 20px

# Animations
Fade in/out: 200ms InOutCubic easing
```

### ProjectCard & HistoryCard

**位置**：
- `/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/pages/projects_page.py`
- `/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/pages/history_page.py`

#### API

```python
# ProjectCard
class ProjectCard(QFrame):
    clicked = pyqtSignal(Project)
    delete_requested = pyqtSignal(Project)

card = ProjectCard(project)
card.clicked.connect(handle_click)
card.delete_requested.connect(handle_delete)

# HistoryCard
class HistoryCard(QFrame):
    report_requested = pyqtSignal(Project)

card = HistoryCard(project)
card.report_requested.connect(handle_report)
```

---

## 样式系统

### ThemeManager

**位置**：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/styles/theme_manager.py`

#### 使用方法

```python
from ui.styles.theme_manager import ThemeManager, Theme

# 获取单例实例
theme = ThemeManager()

# 获取颜色
color = theme.get_color('primary-red')  # Returns '#DC2626'

# 获取所有颜色
colors = theme.colors  # Dict of all color values

# 切换主题
theme.set_theme(Theme.DARK)  # 切换到暗色模式
theme.toggle_theme()         # 在亮/暗模式间切换

# 应用样式表
stylesheet = theme.get_stylesheet()
widget.setStyleSheet(stylesheet)
```

#### 颜色规范

```python
# 主要颜色
LIGHT_COLORS = {
    # Backgrounds
    'bg-main': '#FAFAFA',         # 主背景
    'bg-card': '#FFFFFF',         # 卡片背景
    'bg-sidebar': '#000000',      # 导航栏背景
    'bg-drop-area': '#FAFAFA',    # 拖放区
    'bg-hover': '#F5F5F5',        # Hover 状态

    # Text
    'text-primary': '#000000',    # 主文本
    'text-secondary': '#666666',  # 次要文本
    'text-muted': '#999999',      # 辅助文本
    'text-inverse': '#FAFAFA',    # 反色文本

    # Borders
    'border-default': '#E5E5E5',  # 默认边框
    'border-strong': '#000000',   # 强调边框

    # Primary - Brand Red
    'primary-red': '#DC2626',           # 品牌红
    'primary-red-hover': '#B91C1C',     # Hover 深红

    # Semantic
    'success': '#22C55E',         # 成功
    'info': '#3B82F6',            # 信息
    'warning': '#F59E0B',         # 警告
    'danger': '#EF4444',          # 危险

    # Shadows
    'shadow-sm': 'rgba(0, 0, 0, 0.05)',
    'shadow-md': 'rgba(0, 0, 0, 0.1)',
    'shadow-lg': 'rgba(0, 0, 0, 0.15)',
}
```

#### 间距系统

```python
SPACING = {
    'xs': '4px',     # 紧凑
    'sm': '8px',     # 小
    'md': '16px',    # 中
    'lg': '24px',    # 大
    'xl': '32px',    # 特大
    '2xl': '48px',   # 超大
    '3xl': '64px',   # 巨大
}
```

#### 圆角系统

```python
RADIUS = {
    'none': '0px',         # 无圆角（主要使用）
    'sm': '4px',           # 小圆角
    'md': '6px',           # 中圆角
    'lg': '8px',           # 大圆角
    'xl': '12px',          # 特大圆角
    'full': '9999px',      # 完全圆形
}
```

### 字体系统

**位置**：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/styles/fonts.py`

#### 字体族

```python
FONT_FAMILIES = {
    'ui': ['Sora', 'PingFang SC', 'Microsoft YaHei', 'sans-serif'],
    'data': ['IBM Plex Mono', 'Monaco', 'Consolas', 'monospace'],
    'chinese': ['PingFang SC', 'Microsoft YaHei', 'SimSun'],
}
```

#### 字体大小

```python
FONT_SIZES = {
    'title': 48,      # 页面主标题
    'subtitle': 24,   # 副标题
    'heading': 18,    # 段落标题
    'body': 14,       # 正文
    'caption': 12,    # 标签说明
    'small': 10,      # 辅助文字
}
```

#### API

```python
from ui.styles import fonts

# 初始化应用字体（在 main 中调用）
fonts.setup_application_fonts(app)

# 获取字体
font = fonts.get_font('ui', 'body', 400)  # family, size, weight
ui_font = fonts.get_ui_font('body', 600)  # size, weight
data_font = fonts.get_data_font('small', 400)

# 快捷方式
title = fonts.font_title()      # 48px Sora 600
subtitle = fonts.font_subtitle() # 24px Sora 600
heading = fonts.font_heading()   # 18px Sora 600
body = fonts.font_body()         # 14px Sora 400
caption = fonts.font_caption()   # 12px Sora 400
small = fonts.font_small()       # 10px IBM Plex Mono 400
data = fonts.font_data()         # 14px IBM Plex Mono 400
```

#### 字体文件

字体文件应放置在：
```
resources/fonts/
├── Sora-VariableFont_wght.ttf
└── IBMPlexMono-Regular.ttf
```

---

## 扩展指南

### 添加新页面

#### 1. 创建页面组件

```python
# ui/pages/my_new_page.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from ui.styles import fonts
from ui.styles.theme_manager import ThemeManager

class MyNewPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.theme = ThemeManager()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(48, 64, 48, 64)
        layout.setSpacing(32)

        title = QLabel("我的新页面")
        title.setFont(fonts.font_title())
        title.setStyleSheet("color: #000000;")
        layout.addWidget(title)

        # Add more components...
```

#### 2. 在主窗口中集成

```python
# ui/main_window_v2.py

def _init_ui(self):
    # ... existing code ...

    # 在 content_stack 中添加新页面
    from ui.pages.my_new_page import MyNewPage
    self.my_page = MyNewPage(self)
    self.content_stack.addWidget(self.my_page)  # index 3

def _on_page_changed(self, page: str):
    page_index = {
        'home': 0,
        'projects': 1,
        'history': 2,
        'my_page': 3,  # 添加映射
    }
    # ... rest of code ...
```

#### 3. 在导航栏中添加按钮

```python
# ui/components/navigation_rail.py

def _init_ui(self):
    # ... existing nav buttons ...

    # 添加新导航按钮
    my_btn = NavButton("📊", active=False)
    my_btn.clicked.connect(lambda: self._on_nav_click('my_page'))
    my_btn.setToolTip("我的页面")
    self.nav_buttons['my_page'] = my_btn
    nav_layout.addWidget(my_btn, 0, Qt.AlignmentFlag.AlignHCenter)
```

### 创建自定义组件

#### 组件模板

```python
# ui/components/my_component.py
from PyQt6.QtWidgets import QFrame, QVBoxLayout
from PyQt6.QtCore import pyqtSignal
from ui.styles.theme_manager import ThemeManager
from ui.styles import fonts

class MyComponent(QFrame):
    """
    自定义组件

    Signals:
        value_changed(int): 当值改变时触发

    Usage:
        component = MyComponent()
        component.value_changed.connect(handler)
    """

    # Signals
    value_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.theme = ThemeManager()
        self._value = 0
        self._init_ui()
        self._apply_styles()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        # Add widgets...

    def _apply_styles(self):
        """Apply Japanese-Swiss design styles"""
        c = self.theme.colors
        self.setStyleSheet(f"""
            MyComponent {{
                background-color: {c['bg-card']};
                border: 1px solid {c['border-default']};
                border-radius: 0px;
            }}
        """)

    # Public API
    def set_value(self, value: int):
        if self._value != value:
            self._value = value
            self.value_changed.emit(value)

    def get_value(self) -> int:
        return self._value
```

### 与后端集成

#### 处理线程模式

```python
from PyQt6.QtCore import QThread, pyqtSignal

class MyProcessingThread(QThread):
    progress = pyqtSignal(int, str)  # percentage, message
    finished = pyqtSignal(bool, str)  # success, message

    def __init__(self, project: Project):
        super().__init__()
        self.project = project
        self._cancelled = False

    def run(self):
        try:
            # 执行耗时操作
            for i in range(100):
                if self._cancelled:
                    self.finished.emit(False, "Cancelled")
                    return

                # Do work...
                self.progress.emit(i, f"Processing {i}%")

            self.finished.emit(True, "Completed")

        except Exception as e:
            self.finished.emit(False, str(e))

    def cancel(self):
        self._cancelled = True
```

#### 在 UI 中使用

```python
def start_processing(self):
    self._thread = MyProcessingThread(self.project)
    self._thread.progress.connect(self._on_progress)
    self._thread.finished.connect(self._on_finished)
    self._thread.start()

def _on_progress(self, percentage: int, message: str):
    self.progress_label.setText(f"{percentage}%: {message}")

def _on_finished(self, success: bool, message: str):
    if success:
        QMessageBox.information(self, "Success", message)
    else:
        QMessageBox.warning(self, "Error", message)
```

---

## 测试指南

### 运行测试

#### 单元测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试文件
python -m pytest tests/test_components.py

# 带详细输出
python -m pytest -v tests/
```

#### UI 测试

```bash
# 启动 v2 界面测试
python test_v2_ui.py

# 直接运行主窗口
python -m ui.main_window_v2
```

### 编写组件测试

```python
# tests/test_upload_card.py
import pytest
from PyQt6.QtWidgets import QApplication
from ui.components.upload_card import UploadCard

@pytest.fixture
def app():
    """Create QApplication instance"""
    app = QApplication([])
    yield app
    app.quit()

@pytest.fixture
def card(app):
    """Create UploadCard instance"""
    return UploadCard(
        card_type="source",
        title_en="TEST",
        title_cn="测试",
        subtitle="Test Card",
        accent_color="#DC2626"
    )

def test_initial_state(card):
    """Test card initial state"""
    assert card.get_file_count() == 0
    assert card.get_files() == []

def test_add_files(card, tmp_path):
    """Test file addition"""
    # Create temporary PDF
    pdf_file = tmp_path / "test.pdf"
    pdf_file.write_text("test content")

    # Add file
    card._add_files([str(pdf_file)])

    assert card.get_file_count() == 1
    assert len(card.get_files()) == 1

def test_clear_files(card, tmp_path):
    """Test file clearing"""
    pdf_file = tmp_path / "test.pdf"
    pdf_file.write_text("test content")

    card._add_files([str(pdf_file)])
    card.clear_files()

    assert card.get_file_count() == 0
```

### 测试覆盖率

```bash
# 生成覆盖率报告
python -m pytest --cov=ui --cov-report=html tests/

# 查看报告
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

---

## 故障排查

### 常见开发问题

#### 1. 字体未加载

**症状**：界面使用系统默认字体，不是 Sora

**解决方案**：
```python
# 检查字体文件路径
import os
font_path = "resources/fonts/Sora-VariableFont_wght.ttf"
print(f"Font exists: {os.path.exists(font_path)}")

# 确保在 main() 中调用
fonts.setup_application_fonts(app)
```

#### 2. 主题颜色不生效

**症状**：组件使用硬编码颜色而不是主题颜色

**解决方案**：
```python
# 错误：硬编码颜色
self.setStyleSheet("background-color: #DC2626;")

# 正确：使用主题管理器
theme = ThemeManager()
self.setStyleSheet(f"background-color: {theme.get_color('primary-red')};")
```

#### 3. 信号未连接

**症状**：点击按钮没有反应

**调试步骤**：
```python
# 添加调试输出
button.clicked.connect(lambda: print("Button clicked!"))

# 检查信号是否正确定义
class MyComponent(QWidget):
    my_signal = pyqtSignal(str)  # 确保在类级别定义

    def trigger(self):
        self.my_signal.emit("test")  # 发射信号
```

#### 4. 布局问题

**症状**：组件位置不正确或重叠

**调试技巧**：
```python
# 显示边框以查看布局
widget.setStyleSheet("border: 2px solid red;")

# 检查布局设置
layout.setContentsMargins(left, top, right, bottom)
layout.setSpacing(spacing)

# 查看组件大小
print(f"Size: {widget.size()}")
print(f"Minimum: {widget.minimumSize()}")
```

### 性能优化

#### 1. 减少重绘

```python
# 批量更新时使用 setUpdatesEnabled
widget.setUpdatesEnabled(False)
# ... make multiple changes ...
widget.setUpdatesEnabled(True)
widget.update()
```

#### 2. 延迟加载

```python
def _init_ui(self):
    # 立即加载关键组件
    self.nav_rail = NavigationRail()

    # 延迟加载次要页面
    self.projects_page = None

def show_projects(self):
    if self.projects_page is None:
        self.projects_page = ProjectsPage(self.manager, self)
        self.content_stack.addWidget(self.projects_page)
    self.content_stack.setCurrentWidget(self.projects_page)
```

#### 3. 缓存样式表

```python
class MyComponent:
    _stylesheet_cache = None

    def _get_stylesheet(self) -> str:
        if self._stylesheet_cache is None:
            self._stylesheet_cache = self._generate_stylesheet()
        return self._stylesheet_cache
```

### 调试工具

#### Qt 调试输出

```python
import os
os.environ['QT_DEBUG_PLUGINS'] = '1'  # 显示插件加载信息

# PyQt6 调试
from PyQt6.QtCore import qDebug, qWarning, qCritical
qDebug("Debug message")
qWarning("Warning message")
qCritical("Critical message")
```

#### 组件检查器

```python
def print_widget_tree(widget, indent=0):
    """打印组件树结构"""
    print("  " * indent + f"{widget.__class__.__name__}: {widget.objectName()}")
    for child in widget.children():
        if isinstance(child, QWidget):
            print_widget_tree(child, indent + 1)

# 使用
print_widget_tree(main_window)
```

---

## 代码规范

### 命名约定

```python
# 类名：PascalCase
class NavigationRail(QWidget):
    pass

# 函数/方法：snake_case
def create_upload_card():
    pass

# 私有方法：_前缀
def _init_ui(self):
    pass

# 常量：UPPER_SNAKE_CASE
MAX_FILE_SIZE = 500_000_000

# 信号：动词_过去时
files_added = pyqtSignal(list)
page_changed = pyqtSignal(str)
```

### 文档字符串

```python
def create_card(title: str, color: str) -> UploadCard:
    """
    创建上传卡片

    Args:
        title: 卡片标题
        color: 强调色（十六进制格式，如 "#DC2626"）

    Returns:
        UploadCard: 配置好的卡片实例

    Raises:
        ValueError: 如果颜色格式无效

    Example:
        >>> card = create_card("原典文献", "#DC2626")
        >>> card.show()
    """
    pass
```

### 类型注解

```python
from typing import List, Optional, Dict, Callable
from models.project import Project

def process_files(
    files: List[str],
    project: Project,
    callback: Optional[Callable[[int], None]] = None
) -> Dict[str, int]:
    """处理文件列表"""
    results = {}
    for i, file in enumerate(files):
        if callback:
            callback(i)
        # Process file...
    return results
```

---

## 参考资源

### 内部文档

- 用户指南：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/USER_GUIDE_V2.md`
- 设计系统：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/DESIGN_SYSTEM_V2.md`
- 项目备忘录：`/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/CLAUDE.md`

### PyQt6 文档

- [PyQt6 官方文档](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [Qt6 C++ 文档](https://doc.qt.io/qt-6/)（API 相同）

### 设计灵感

- [Swiss Design Principles](https://www.swissdesignawards.ch/)
- [Japanese Typography](https://www.typography.com/)

---

**Developed with ❤ by 引典团队**
