# 响应式架构实现文档
# Responsive Architecture Implementation

## 概述 Overview

引典 v2.0 现已实现完整的响应式架构,支持从 1024×768 到 4K (3840×2160) 的所有分辨率。

Yindian v2.0 now features a complete responsive architecture supporting all resolutions from 1024×768 to 4K (3840×2160).

## 断点系统 Breakpoint System

| Breakpoint | Range | 描述 Description |
|------------|-------|------------------|
| xs | < 1024px | 小窗口 Small window |
| sm | 1024-1279px | 标准笔记本 Standard laptop |
| md | 1280-1599px | 标准桌面 Standard desktop (默认 default) |
| lg | 1600-1919px | 大屏幕 Large screen |
| xl | 1920-2559px | Full HD |
| 2xl | ≥ 2560px | 2K/4K |

## 实现的功能 Implemented Features

### 1. 响应式管理器 Responsive Manager

位置: `ui/styles/responsive.py`

**核心方法 Core Methods:**

```python
from ui.styles.responsive import get_responsive_manager

manager = get_responsive_manager()

# 获取当前断点
breakpoint = manager.get_breakpoint()  # 'xs', 'sm', 'md', etc.

# 获取响应式值
nav_width = manager.get_nav_width()  # 48px (xs/sm) or 64px (md+)
card_padding = manager.get_card_padding()  # 12-40px based on breakpoint
drop_height = manager.get_drop_zone_height()  # 140-240px
font_scale = manager.get_font_scale()  # 0.85-1.15x
should_stack = manager.should_stack_cards()  # True on xs/sm

# 监听断点变化
manager.breakpoint_changed.connect(on_breakpoint_changed)
```

### 2. 导航栏 Navigation Rail

文件: `ui/components/navigation_rail.py`

**响应式行为:**
- xs/sm: 48px 宽度,40px 按钮
- md+: 64px 宽度,44-52px 按钮(根据断点)

**实现细节:**
```python
class NavigationRail(QWidget):
    def __init__(self):
        self._responsive = get_responsive_manager()
        nav_width = self._responsive.get_nav_width()
        self.setFixedWidth(nav_width)

        # 连接断点变化信号
        self._responsive.breakpoint_changed.connect(self._on_breakpoint_changed)

    def update_responsive_layout(self):
        """更新响应式布局"""
        nav_width = self._responsive.get_nav_width()
        self.setFixedWidth(nav_width)

        # 更新所有按钮尺寸
        for btn in self.nav_buttons.values():
            btn.update_responsive_size()
```

**无障碍支持 Accessibility:**
- 所有按钮都有 `accessibleName` 和 `accessibleDescription`
- 键盘导航完全支持
- 提示文本和工具提示

### 3. 上传卡片 Upload Cards

文件: `ui/components/upload_card.py`

**响应式行为:**
- 内边距: 12px (xs) → 40px (2xl)
- 拖放区高度: 140px (xs) → 240px (2xl)
- 布局: xs/sm 单列堆叠, md+ 双列并排

**实现细节:**
```python
class UploadCard(QFrame):
    def __init__(self):
        self._responsive = get_responsive_manager()

        # 响应式内边距
        padding = self._responsive.get_card_padding()
        layout.setContentsMargins(padding, padding, padding, padding)

        # 响应式拖放区高度
        drop_height = self._responsive.get_drop_zone_height()
        drop_zone.setMinimumHeight(drop_height)

        # 连接断点变化信号
        self._responsive.breakpoint_changed.connect(self._on_breakpoint_changed)

    def update_responsive_layout(self):
        """更新响应式布局"""
        padding = self._responsive.get_card_padding()
        self.layout().setContentsMargins(padding, padding, padding, padding)

        drop_height = self._responsive.get_drop_zone_height()
        self.drop_zone.setMinimumHeight(drop_height)
```

**无障碍支持:**
- 卡片和拖放区都有描述性 ARIA 标签
- 支持键盘和屏幕阅读器
- 拖放操作的清晰反馈

### 4. 主窗口 Main Window

文件: `ui/main_window_v2.py`

**响应式行为:**
- 最小窗口: 1024×768
- 默认窗口: 1440×900
- 内容区内边距: 16px (xs) → 64px (2xl)
- 卡片容器: xs/sm 垂直堆叠, md+ 水平并排

**实现细节:**
```python
class MainWindow(QMainWindow):
    def _init_ui(self):
        self._responsive = get_responsive_manager()

        # 设置窗口尺寸约束
        min_w, min_h = self._responsive.get_minimum_window_size()
        self.setMinimumSize(min_w, min_h)

        default_w, default_h = self._responsive.get_default_window_size()
        self.resize(default_w, default_h)

    def resizeEvent(self, event):
        """窗口调整大小事件"""
        super().resizeEvent(event)

        if hasattr(self, '_responsive'):
            old_breakpoint = self._responsive.get_breakpoint()
            new_size = event.size()
            self._responsive.update_window_size(new_size.width(), new_size.height())
            new_breakpoint = self._responsive.get_breakpoint()

            # 更新导航栏
            if hasattr(self, 'nav_rail'):
                nav_width = self._responsive.get_nav_width()
                self.nav_rail.setFixedWidth(nav_width)

            # 如果断点改变且影响卡片布局,重新布局
            if old_breakpoint != new_breakpoint:
                old_stack = old_breakpoint in ['xs', 'sm']
                new_stack = new_breakpoint in ['xs', 'sm']
                if old_stack != new_stack:
                    self._update_cards_layout()

    def _update_cards_layout(self):
        """更新卡片布局 - 在堆叠和并排之间切换"""
        # 移除旧布局
        old_layout = self.cards_container.layout()
        if old_layout:
            self.source_card.setParent(None)
            self.target_card.setParent(None)
            QWidget().setLayout(old_layout)

        # 重新创建布局
        self._setup_cards_layout()

        # 重新添加卡片
        self.cards_container.layout().addWidget(self.source_card)
        self.cards_container.layout().addWidget(self.target_card)
```

## 测试覆盖 Test Coverage

位置: `tests/ui/test_responsive.py`

**测试类别:**
1. ✅ ResponsiveManager - 断点计算、值获取、信号
2. ✅ NavigationRail - 宽度更新、按钮尺寸
3. ✅ UploadCard - 内边距、拖放区高度
4. ✅ MainWindow - 窗口调整、布局切换
5. ✅ Accessibility - 无障碍属性

**运行测试:**
```bash
cd software
source venv/bin/activate
python -m pytest tests/ui/test_responsive.py -v
```

**测试结果:**
- 20 个测试全部通过 ✅
- 覆盖所有断点 (xs, sm, md, lg, xl, 2xl)
- 覆盖所有响应式功能

## 使用指南 Usage Guide

### 为新组件添加响应式支持

```python
from ui.styles.responsive import get_responsive_manager

class MyComponent(QWidget):
    def __init__(self):
        super().__init__()
        self._responsive = get_responsive_manager()

        # 初始化时使用响应式值
        padding = self._responsive.get_card_padding()

        # 连接断点变化信号
        self._responsive.breakpoint_changed.connect(self._on_breakpoint_changed)

    def _on_breakpoint_changed(self, breakpoint: str):
        """响应断点变化"""
        self.update_responsive_layout()

    def update_responsive_layout(self):
        """更新响应式布局"""
        # 根据新断点更新组件样式
        padding = self._responsive.get_card_padding()
        self.layout().setContentsMargins(padding, padding, padding, padding)
```

### 添加新的响应式值

在 `responsive.py` 中添加新方法:

```python
def get_my_custom_value(self) -> int:
    """计算自定义响应式值"""
    value_map = {
        'xs': 10,
        'sm': 15,
        'md': 20,
        'lg': 25,
        'xl': 30,
        '2xl': 35
    }
    return value_map.get(self._current_breakpoint, 20)
```

## 性能考虑 Performance Considerations

1. **单例模式**: ResponsiveManager 使用单例模式,整个应用共享一个实例
2. **信号驱动**: 只在断点实际改变时触发更新,避免不必要的重绘
3. **延迟更新**: 组件只在收到断点变化信号时更新,不是每次 resize 都更新
4. **高效计算**: 所有响应式值都是简单的字典查找,性能开销极小

## 设计原则 Design Principles

1. **Japanese-Swiss 极简主义**: 所有响应式调整保持设计语言的一致性
2. **渐进增强**: 小屏幕提供核心功能,大屏幕增强体验
3. **无障碍优先**: 所有响应式组件都支持键盘导航和屏幕阅读器
4. **流畅过渡**: 断点变化时平滑过渡,无视觉跳跃

## 已知问题 Known Issues

无 None

## 下一步 Next Steps

建议的增强功能:
1. ✅ 添加字体缩放 (已实现)
2. ✅ 添加卡片堆叠/并排切换 (已实现)
3. ⏳ 添加响应式表格布局
4. ⏳ 添加响应式对话框
5. ⏳ 添加响应式图表组件

## 维护者 Maintainers

- 李周渊 (Li Zhouyuan)
- Claude Sonnet 4.5 (Implementation Assistant)

---

最后更新: 2026-02-05
Last updated: 2026-02-05
