# UI 实现状态 — Pencil 设计 → PyQt6 代码

> 本文档记录 Pencil 设计稿到 PyQt6 代码的实现进度和待办事项。
> 供后续开发者（包括 AI 助手）继续完善时参考。

---

## 项目概况

- **设计工具**: Pencil MCP (Claude 内置)
- **实现框架**: PyQt6 (桌面应用)
- **设计风格**: Apple-Minimal (极简白底、克制用色)
- **环境变量**: `YINDIAN_UI_VERSION=v2` 选择 v2 界面
- **启动方式**: `引典v2.app` (macOS .app 封装) 或 `./venv/bin/python3 main.py`

---

## 文件结构

```
ui/
├── main_window_v2.py          # 主窗口 (Home 页面)
├── strings.py                 # 所有 UI 文字集中管理
├── components/
│   ├── upload_card.py         # 上传卡片组件
│   ├── navigation_rail.py     # 侧边导航栏
│   ├── banner_message.py      # 横幅消息
│   └── toast_notification.py  # Toast 通知
├── dialogs/
│   └── settings_dialog.py     # 设置对话框
├── pages/
│   └── history_page.py        # 历史记录页面
└── styles/
    ├── theme_manager.py       # 主题管理器 (颜色令牌)
    ├── fonts.py               # 字体管理
    └── responsive.py          # 响应式布局
```

---

## 实现状态

### 已完成 (2026-02-07)

#### Home 页面 (`ui/main_window_v2.py`)
- [x] 标题: Space Grotesk 32px 600, letter-spacing -1px
- [x] 副标题: Inter Variable 15px, color text-secondary
- [x] 内容区域 margin: [64, 0, 64, 0], spacing 36px
- [x] 卡片之间 gap: 32px
- [x] 开始按钮: fixedSize(260, 48), font 15px 500
- [x] 状态文字: Inter Variable 12px
- [x] 页脚: Inter Variable 11px, margin [64, 8, 64, 8]

#### 上传卡片 (`ui/components/upload_card.py`)
- [x] 卡片容器: border-radius 2px, 1px solid border
- [x] Header: 彩色圆点 8x8 + 标题 Space Grotesk 15px 600 + 文件计数 Inter 13px
- [x] Drop Zone: 固定高度 200px, 默认无边框, hover 无边框
- [x] Footer: Space Grotesk 11px 500, letter-spacing 1px
- [x] Hover 动画: 边框颜色渐变 200ms
- [x] 无阴影 (Apple 极简)

#### 历史记录 (`ui/pages/history_page.py`)
- [x] Padding: [48, 40, 48, 40]
- [x] 表格布局: 表头 44px, 数据行 56px
- [x] 搜索框: 240x36
- [x] 统计卡片: Space Grotesk 28px
- [x] 行 hover 动画: 150ms OutCubic

#### 设置对话框 (`ui/dialogs/settings_dialog.py`)
- [x] 固定宽度 600px
- [x] 自定义 Header: "设置" + X 关闭按钮
- [x] Tab bar: RED 下划线 (#DC2626)
- [x] OCR 引擎选项: 垂直 radio 布局, 带边框 frame
- [x] PaddleOCR 选中态: 红色边框 + 浅红背景
- [x] API Key 输入: 40px 高度 + "测试连接" 按钮
- [x] Footer: border-top + 取消/保存按钮

#### 文字管理 (`ui/strings.py`)
- [x] 所有 UI 文字集中管理
- [x] 中英文双语支持
- [x] 带变量的文字模板

---

### 仍需优化的细节

以下是 Pencil 设计与当前实现之间**可能仍有差距**的部分，需要逐一对照截图验证：

#### 视觉微调
- [ ] **字体渲染**: 确认 Space Grotesk 和 Inter Variable 在 macOS 上正确加载（检查 Qt 字体注册日志）
- [ ] **间距像素级对齐**: 实际运行截图与 Pencil 截图逐像素对比
- [ ] **图标一致性**: 当前使用 emoji 图标 (📄 等)，Pencil 设计中可能使用 Material Icons
- [ ] **按钮圆角**: 开始按钮是否应为 2px 圆角 (与卡片一致)
- [ ] **输入框样式**: 搜索框和 API Key 输入框的 placeholder 颜色是否匹配

#### 功能性
- [ ] **暗色模式**: 设置中有暗色模式开关，但 ThemeManager 的 DARK_COLORS 可能未完全定义
- [ ] **响应式布局**: upload_card 的 `update_responsive_layout()` 当前为空 (pass)，大屏/小屏适配可能需要恢复
- [ ] **Tab 切换**: 设置对话框除 OCR 引擎标签页外，其他标签页 (匹配参数、性能优化、导出设置) 的样式是否已统一到 Pencil 规范
- [ ] **Toast 通知**: toast_notification.py 的样式是否匹配 Pencil 设计

---

## 关键技术注意事项

### 1. ThemeManager 初始化
之前有 bug：`ThemeManager.__init__()` 没有调用 `_apply_theme()`，导致全局 QSS 不生效。已修复。

### 2. 字体注册顺序
Qt 将 Inter 可变字体注册为 `"Inter Variable"`（不是 `"Inter"`）。在所有 QSS 的 font-family 中必须写：
```css
font-family: 'Inter Variable', 'Inter', sans-serif;
```

### 3. 测试命令
```bash
cd "17 文本引文自动匹配/software"
YINDIAN_UI_VERSION=v2 ./venv/bin/python3 main.py
```

语法检查：
```bash
./venv/bin/python3 -c "compile(open('ui/components/upload_card.py').read(), 'upload_card.py', 'exec')"
```

运行时导入测试：
```bash
YINDIAN_UI_VERSION=v2 ./venv/bin/python3 -c "
from PyQt6.QtWidgets import QApplication; import sys; app = QApplication(sys.argv)
from ui.components.upload_card import UploadCard
from ui.pages.history_page import HistoryPage
from ui.main_window_v2 import MainWindow
print('All imports OK')
"
```

### 4. 设计参照文档
- **Pencil 精确参数**: `docs/PENCIL_DESIGN_SPEC.md` (本目录)
- **旧版设计系统**: `docs/DESIGN_SYSTEM.md` (Japanese-Swiss 风格，已部分过时)
- **颜色令牌**: `ui/styles/theme_manager.py` 中的 `LIGHT_COLORS`

### 5. 设计系统演变
项目经历了以下设计迭代：
1. **Japanese-Swiss Design** (v1) — 0px 圆角、Sora 字体、IBM Plex Mono
2. **Apple-Minimal Design** (v2, 当前) — 2px 圆角、Space Grotesk + Inter Variable 字体、更克制的用色

`docs/DESIGN_SYSTEM.md` 记录的是 v1 规范，部分内容已过时。以 `docs/PENCIL_DESIGN_SPEC.md` 为准。

---

## 给下一位开发者的建议

1. **先运行看效果**: 启动应用对照 Pencil 截图，标记差异点
2. **改一处测一处**: 每改一个属性都重新运行确认效果
3. **优先修字体**: 字体加载是否正确影响整体观感
4. **注意 QSS 优先级**: Qt 的样式继承机制与 CSS 不同，子组件 setStyleSheet 会覆盖父组件
5. **颜色用 ThemeManager**: 不要硬编码颜色值，通过 `self.theme.get_color('token-name')` 获取

---

**文档版本**: 1.0
**创建日期**: 2026-02-07
