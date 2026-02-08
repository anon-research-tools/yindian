# Pencil 设计规范 — 引典 v2 UI

> 本文档记录通过 Pencil MCP 工具创建的 UI 设计稿的**精确参数**。
> 所有数值均从 Pencil 节点数据中提取，供后续开发者对照实现。

---

## 设计风格

**Apple-Minimal**：极简白底、克制用色、大量留白、精确排版。

---

## 设计令牌 (Design Tokens)

### 颜色

| Token | Hex | 用途 |
|-------|-----|------|
| `$--white` | `#FFFFFF` | 主背景、卡片背景 |
| `$--black` | `#0D0D0D` | 主文字 |
| `$--gray-secondary` | `#7A7A7A` | 次要文字 |
| `$--gray-muted` | `#B0B0B0` | 辅助文字 |
| `$--gray-border` | `#E8E8E8` | 边框 |
| `$--gray-bg` | `#FAFAFA` | 拖放区背景 |
| `$--red-primary` | `#DC2626` | 品牌红、原典强调色 |
| `$--red-light` | `#FEF2F2` | 选中状态浅红背景 |
| `$--red-hover` | `#B91C1C` | 按钮悬停 |
| `$--blue-info` | `#3B82F6` | 古籍库强调色 |
| `$--green-success` | `#22C55E` | 成功、推荐徽章 |
| `$--sidebar-bg` | `#1A1A1A` | 侧边栏背景 |

### 字体

| 用途 | 字体族 | 注意 |
|------|--------|------|
| 标题、按钮、标签 | `Space Grotesk` | 需安装到 `resources/fonts/` |
| 正文、UI 文本 | `Inter Variable` | Qt 注册为 "Inter Variable"，不是 "Inter" |
| 数据、等宽 | `JetBrains Mono` | 需安装到 `resources/fonts/` |
| 中文 fallback | `PingFang SC` | 系统自带 |

> **重要**：在 QSS 中 font-family 必须写 `'Inter Variable'`（带 Variable），否则 Qt 无法匹配。

---

## 页面一：首页 (Home)

**Pencil 节点**: `s2F9k`

### 整体布局

```
┌──────┬─────────────────────────────────────────┐
│ 64px │                                         │
│      │  padding: [64, 0, 64, 0] (上下64, 左右不限) │
│  侧  │                                         │
│  边  │  ┌─────────────────────────────────────┐│
│  栏  │  │ 引典 · 引文智能匹配     (title)     ││
│      │  │ 上传文献，智能匹配古籍引文 (subtitle)││
│      │  │                                     ││
│      │  │ ┌──────────┐ 32px ┌──────────┐     ││
│      │  │ │ 原典文献 │  gap │ 古籍典藏 │     ││
│      │  │ └──────────┘      └──────────┘     ││
│      │  │                                     ││
│      │  │      [ ▶ 开始智能匹配 ]              ││
│      │  │      支持批量上传 · 自动OCR...       ││
│      │  │                                     ││
│      │  │ 引典 — 数字文献学核心工具...         ││
│      │  └─────────────────────────────────────┘│
│      │                                         │
└──────┴─────────────────────────────────────────┘
```

### 标题区域

| 元素 | 字体 | 大小 | 字重 | 颜色 | 其他 |
|------|------|------|------|------|------|
| 主标题 | Space Grotesk | 32px | 600 | `#0D0D0D` | `letter-spacing: -1px` |
| 副标题 | Inter Variable | 15px | 400 | `#7A7A7A` | — |

### 内容区域

| 属性 | 值 |
|------|-----|
| 左右 margin | 64px |
| 区块间距 (spacing) | 36px |
| 卡片之间 gap | 32px |

### 操作区域

| 元素 | 属性 |
|------|------|
| 开始按钮 | `fixedSize(260, 48)`, `font-size: 15px`, `font-weight: 500`, `font-family: Space Grotesk`, `bg: #DC2626`, `color: #FFFFFF`, `border-radius: 2px` |
| 状态文字 | `Inter Variable 12px`, `color: #7A7A7A` |
| 按钮与状态间距 | 16px |

### 页脚

| 属性 | 值 |
|------|-----|
| margin | `[64, 8, 64, 8]` (left, top, right, bottom) |
| 字体 | `Inter Variable 11px` |
| 颜色 | `#B0B0B0` |

---

## 页面一·子组件：上传卡片 (UploadCard)

### 卡片容器

| 属性 | 值 |
|------|-----|
| 背景 | `#FFFFFF` |
| 边框 | `1px solid #E8E8E8` |
| 圆角 | **2px** |
| 内边距 | 0（各区域自带 padding） |

### 头部 (Header)

```
┌────────────────────────────────────────────┐
│ ● 原典文献                        0 files  │
│ (dot) (title)                    (count)   │
└────────────────────────────────────────────┘
  padding: [24, 16, 24, 16]
  border-bottom: 1px solid #E8E8E8
```

| 元素 | 属性 |
|------|------|
| 彩色圆点 | 8x8, `border-radius: 4px`, `bg: accent_color` |
| 标题 | Space Grotesk 15px 600, `color: #0D0D0D` |
| 文件计数 | Inter Variable 13px, `color: #7A7A7A` |
| 间距 | dot 与 title 间 10px |

### 拖放区域 (Drop Zone)

| 属性 | 值 |
|------|-----|
| 高度 | **固定 200px** |
| 背景 (默认) | `#FAFAFA`，无边框 |
| 背景 (hover) | `#F5F5F5`，无边框 |
| 背景 (drag-over) | `#FEF2F2`，`2px dashed accent_color` |
| 对齐 | 水平垂直居中 |
| 间距 | 12px |

| 子元素 | 属性 |
|--------|------|
| 图标 | 📄, 32px |
| 主提示 | Inter Variable 14px, `color: #7A7A7A` |
| 次提示 | Inter Variable 12px, `color: #B0B0B0` |

### 底部 (Footer)

```
┌────────────────────────────────────────────┐
│ SOURCE DOCUMENTS                            │
└────────────────────────────────────────────┘
  padding: [24, 12, 24, 12]
```

| 属性 | 值 |
|------|-----|
| 字体 | Space Grotesk 11px 500 |
| letter-spacing | 1px |
| 颜色 | `#B0B0B0` |
| 文本 | 原典 = `SOURCE DOCUMENTS`，古籍 = `REFERENCE LIBRARY` |

### 交互动画

| 事件 | 效果 |
|------|------|
| hover 进入 | 边框从 `#E8E8E8` → `accent_color`，200ms OutCubic |
| hover 离开 | 边框从 `accent_color` → `#E8E8E8`，200ms OutCubic |
| 无阴影 | Apple 极简风格不使用阴影 |

### 强调色分配

| 卡片 | accent_color |
|------|-------------|
| 原典文献 (source) | `#DC2626` (红) |
| 古籍典藏 (target) | `#3B82F6` (蓝) |

---

## 页面二：历史记录 (History)

**Pencil 节点**: `pJCQg`

### 整体布局

| 属性 | 值 |
|------|-----|
| padding | `[48, 40, 48, 40]` (left=48, top=40, right=48, bottom=40) |
| 区块间距 | 32px |

### 头部

```
┌────────────────────────────────────────────┐
│ 处理历史                      [搜索项目...] │
└────────────────────────────────────────────┘
```

| 元素 | 属性 |
|------|------|
| 标题 | Space Grotesk 28px DemiBold, `color: #0D0D0D` |
| 搜索框 | `fixedSize(240, 36)`, `border: 1px solid #E8E8E8`, `border-radius: 0`, `font-size: 13px` |

### 表格

| 部分 | 属性 |
|------|------|
| 表格容器 | `border: 1px solid #E8E8E8`, `border-radius: 0` |
| 表头行 | 高度 44px, `bg: #FAFAFA`, `border-bottom: 1px solid #E8E8E8` |
| 表头字体 | Inter Variable 12px Medium, `color: #7A7A7A` |
| 数据行 | 高度 56px, `bg: #FFFFFF`, `border-bottom: 1px solid #E8E8E8` |
| 行 hover | `bg: #FAFAFA`, 150ms OutCubic 动画 |
| 行内 padding | `[24, 0, 24, 0]` |

#### 列定义

| 列名 | 宽度 | 字体 |
|------|------|------|
| 项目名称 | 300px | UI font body 500 |
| 文件数 | 80px | Space Grotesk 13px |
| 匹配数 | 80px | Space Grotesk 13px (有值=`#22C55E` DemiBold, 无值="—" `#B0B0B0`) |
| 日期 | 140px | small font, `color: #7A7A7A` |
| 状态 | 100px | 徽章样式 |
| 操作 | flex | 按钮组 |

#### 状态徽章

| 状态 | 背景 | 文字色 |
|------|------|--------|
| 已完成 | `#DEF7EC` | `#047857` |
| 失败 | `#FEE2E2` | `#DC2626` |
| 处理中 | `#F5F5F5` | `#7A7A7A` |

样式: `padding: 2px 10px`, `border-radius: 0`, `font-size: 12px`

#### 操作按钮

| 按钮 | 样式 |
|------|------|
| 查看 | `56x28`, `border: 1px solid #3B82F6`, `color: #3B82F6`, hover `bg: #EFF6FF` |
| 文件夹 | `56x28`, `border: 1px solid #E8E8E8`, `color: #7A7A7A`, hover `bg: #F5F5F5` |

### 统计卡片

```
┌──────────┐ 24px ┌──────────┐ 24px ┌──────────┐
│ 总项目数  │ gap  │ 总匹配数  │ gap  │ 处理文件  │
│ 12       │      │ 156      │      │ 45       │
└──────────┘      └──────────┘      └──────────┘
```

| 属性 | 值 |
|------|-----|
| 边框 | `1px solid #E8E8E8`, `border-radius: 0` |
| 内边距 | 24px |
| 间距 | 8px (label 与 value 之间) |
| 标签 | small font, `color: #7A7A7A` |
| 数值 | Space Grotesk 28px DemiBold, `letter-spacing: -1px` |
| 数值颜色 | 默认 `#0D0D0D`，匹配数 `#22C55E` |

---

## 页面三：设置对话框 (Settings)

**Pencil 节点**: `NTXvq`

### 对话框容器

| 属性 | 值 |
|------|-----|
| 宽度 | **固定 600px** |
| 最小高度 | 500px |
| 背景 | `#FFFFFF` |
| 边框 | 无 (Qt dialog frame) |

### 自定义头部

```
┌────────────────────────────────────────────┐
│ 设置                                    ✕  │
└────────────────────────────────────────────┘
  border-bottom: 1px solid #E8E8E8
```

| 元素 | 属性 |
|------|------|
| 标题 "设置" | Space Grotesk 20px 600, `color: #0D0D0D` |
| 关闭按钮 "✕" | 32x32, `font-size: 18px`, `color: #7A7A7A`, hover `color: #0D0D0D` |

### 标签页 (Tab Bar)

| 属性 | 值 |
|------|-----|
| 字体 | Space Grotesk 13px |
| 选中标签 | `color: #0D0D0D`, `font-weight: 500`, `border-bottom: 2px solid #DC2626` (**红色下划线**) |
| 未选中标签 | `color: #7A7A7A` |
| hover | `color: #0D0D0D` |

### OCR 引擎标签页

```
padding: 28px
gap: 24px
```

#### 区域标题

| 属性 | 值 |
|------|-----|
| 文字 | "选择 OCR 引擎" |
| 字体 | Space Grotesk 15px 600 |
| 颜色 | `#0D0D0D` |

#### 引擎选项 (垂直 radio 布局)

每个选项为一个**带边框的 frame**，内部是**垂直布局** (名称在上，描述在下)。

**PaddleOCR (选中态)**:

```
┌─ #DC2626 border ─────────────────────────┐
│ bg: #FEF2F2                               │
│ ○ PaddleOCR              [推荐] badge     │
│   推荐 · 离线使用 · 无需 API Key          │
└───────────────────────────────────────────┘
  padding: [20, 16] (上下16, 左右20)
  gap: 内部14px
```

| 属性 | 值 |
|------|-----|
| 边框 | `1px solid #DC2626` |
| 背景 | `#FEF2F2` |
| Radio 按钮 | 18px |
| 名称 | 14px 500, `color: #0D0D0D` |
| 描述 | 12px, `color: #7A7A7A` |
| 推荐徽章 | `bg: #22C55E`, `color: white`, `font-size: 10px`, `padding: 3px 8px`, `border-radius: 8px` |

**Gemini API (未选中态)**:

```
┌─ #E8E8E8 border ─────────────────────────┐
│ bg: #FFFFFF                               │
│ ○ Gemini API                              │
│   高级 · 在线使用 · 需要 API Key          │
└───────────────────────────────────────────┘
  padding: [20, 16]
```

| 属性 | 值 |
|------|-----|
| 边框 | `1px solid #E8E8E8` |
| 背景 | `#FFFFFF` |

#### API Key 输入区

| 元素 | 属性 |
|------|------|
| 输入框 | 高度 40px, `border: 1px solid #E8E8E8`, `border-radius: 0`, `padding: 0 14px`, `font-size: 13px`, `placeholder: "输入 Gemini API Key..."` |
| 输入框 focus | `border-color: #0D0D0D` |
| 测试按钮 | "测试连接", 高度 40px, `font-size: 12px`, `border: 1px solid #E8E8E8`, `color: #0D0D0D` |

### 底部按钮栏 (Footer)

```
┌────────────────────────────────────────────┐
│ border-top: 1px solid #E8E8E8              │
│                           [取消]  [保存]   │
└────────────────────────────────────────────┘
```

| 元素 | 属性 |
|------|------|
| 取消按钮 | `padding: [10, 24]`, Space Grotesk 13px 500, `color: #7A7A7A`, `border: 1px solid #E8E8E8` |
| 保存按钮 | `padding: [10, 24]`, Space Grotesk 13px 500, `bg: #DC2626`, `color: white` |

---

## 侧边栏 (Navigation Rail)

| 属性 | 值 |
|------|-----|
| 宽度 | 64px (固定) |
| 背景 | `#1A1A1A` |
| padding | 32px (上下) |

### Logo

| 属性 | 值 |
|------|-----|
| 尺寸 | 32x32 |
| 背景 | `#DC2626` |
| 文字 | "引", 18px bold, `color: #FAFAFA` |
| 圆角 | 6px |

### 导航按钮

| 属性 | 值 |
|------|-----|
| 尺寸 | 40x40 |
| 图标 | 18px emoji |
| 默认色 | `#999999` |
| hover 色 | `#FAFAFA`, `bg: rgba(255,255,255,0.05)` |
| 选中色 | `#FAFAFA`, `bg: rgba(255,255,255,0.1)` |

### 用户头像

| 属性 | 值 |
|------|-----|
| 尺寸 | 32x32 |
| 背景 | `#333333` |
| 文字 | 14px 500, `color: #FAFAFA` |
| 圆角 | 6px |

---

## 文字内容 (Strings)

所有 UI 文字集中管理在 `ui/strings.py`，以下为 Pencil 设计中确定的关键文字：

| Key | 中文值 |
|-----|--------|
| `main_title` | 引典 · 引文智能匹配 |
| `main_subtitle` | 上传文献，智能匹配古籍引文 |
| `btn_start_matching` | ▶  开始智能匹配 |
| `copyright` | 引典 — 数字文献学核心工具 · Developed by 李周渊 |
| `drop_hint_main` | 拖放 PDF 文件到此处 |
| `drop_hint_sub` | 或点击选择文件 |
| `file_count_label` | {count} files |
| `source_card_footer` | SOURCE DOCUMENTS |
| `target_card_footer` | REFERENCE LIBRARY |
| `ocr_group_title` | 选择 OCR 引擎 |
| `ocr_paddle_label` | PaddleOCR |
| `ocr_paddle_desc` | 推荐 · 离线使用 · 无需 API Key |
| `ocr_gemini_label` | Gemini API |
| `ocr_gemini_desc` | 高级 · 在线使用 · 需要 API Key |

---

## Pencil 节点 ID 参考

如需在 Pencil MCP 中查看或修改设计，使用以下节点 ID：

| 页面 | 节点 ID |
|------|---------|
| Home (首页) | `s2F9k` |
| History (历史记录) | `pJCQg` |
| Settings (设置对话框) | `NTXvq` |

---

**文档版本**: 1.0
**创建日期**: 2026-02-07
**来源**: Pencil MCP 设计稿节点数据 (depth 2-4 提取)
