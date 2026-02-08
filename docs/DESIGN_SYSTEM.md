# Japanese-Swiss Design System v2

> **引典界面设计系统文档**
>
> 融合日式极简与瑞士设计的现代化设计语言

---

## 目录

- [设计哲学](#设计哲学)
- [视觉语言](#视觉语言)
- [组件库](#组件库)
- [设计模式](#设计模式)
- [无障碍访问](#无障碍访问)
- [实现指南](#实现指南)

---

## 设计哲学

### Japanese-Swiss 设计原则

**Japanese-Swiss Design** 是日本极简主义与瑞士国际主义平面设计的融合。这种设计语言强调：

#### 1. 本质主义 (Essentialism)

> "减法设计" - Less is More

- **去装饰化**：移除所有非功能性装饰
- **功能优先**：每个元素都有明确目的
- **空白利用**：留白作为设计的积极元素
- **信息层次**：通过大小、位置、颜色建立清晰层次

**应用实例**：
```
❌ 避免：
- 阴影效果
- 渐变背景
- 花哨图标
- 装饰性边框

✅ 采用：
- 平面设计
- 纯色背景
- 简洁图标（emoji）
- 功能性边框
```

#### 2. 几何精确 (Geometric Precision)

> "网格系统" - Grid-Based Design

- **严格网格**：所有元素对齐到 4px 基础网格
- **尖锐边角**：0px 圆角，保持几何纯粹性
- **精确间距**：使用 4px 倍数的间距系统
- **比例协调**：遵循黄金比例和斐波那契数列

**网格系统**：
```
基础单位: 4px
间距倍数: 4, 8, 12, 16, 24, 32, 48, 64, 96

组件对齐:
- 小间距: 4px, 8px
- 中间距: 16px, 24px
- 大间距: 32px, 48px, 64px

容器内边距:
- 卡片: 24px
- 页面: 48px (水平), 64px (垂直)
```

#### 3. 排版优先 (Typography-First)

> "文字为王" - Typography as Design

- **字体层次**：使用大小、粗细、间距建立层次
- **可读性**：优化行高、字距、段距
- **双语和谐**：西文与中文字体完美配对
- **语义清晰**：字体选择反映内容性质

**字体配对**：
```
UI 文本 → Sora (Latin) + PingFang SC (中文)
数据文本 → IBM Plex Mono (等宽)
标题 → Sora 600 weight
正文 → Sora 400 weight
```

#### 4. 克制色彩 (Restrained Color Palette)

> "黑白优先，色彩点缀" - Monochrome + Accent

- **主色调**：黑色、白色、灰色系
- **强调色**：红色（品牌）、蓝色（信息）
- **语义色**：绿色（成功）、橙色（警告）、红色（危险）
- **对比度**：确保 WCAG AA 级别可访问性

**色彩使用原则**：
```
80% → 黑白灰
15% → 强调色（红/蓝）
5% → 语义色（绿/橙/红）

避免：
- 过多颜色
- 低对比度
- 纯黑（使用 #000000 除外）
- 彩色文本（除强调色外）
```

### 设计决策

#### 为什么选择 0px 圆角？

**理由**：
1. **几何纯粹性**：尖角更符合瑞士设计传统
2. **视觉清晰**：边界明确，信息层次清楚
3. **屏幕优化**：在像素网格上渲染更清晰
4. **专业感**：传达严肃、专业的气质

**例外**：
- Logo: 6px 圆角（视觉柔和）
- 用户头像: 6px 圆角（亲和力）
- 状态徽章: 12px 圆角（可识别性）

#### 为什么选择 Sora 字体？

**理由**：
1. **可变字体**：支持 100-900 字重，灵活性高
2. **几何形态**：字形简洁，几何感强
3. **多语言**：拉丁字符与中文搭配和谐
4. **现代感**：适合数字界面

#### 为什么选择红色作为主色？

**理由**：
1. **文化意义**：中国传统文化中的吉祥色
2. **引典品牌**：Logo 使用红色
3. **视觉冲击**：在黑白背景中突出
4. **情感联系**：传达热情、专注

---

## 视觉语言

### 色彩系统

#### 主色板 (Primary Palette)

```
┌─────────────────────────────────────────┐
│ 黑白灰系统 (Monochrome)                │
├─────────────────────────────────────────┤
│ #000000  ██████  纯黑 (文本、边框)      │
│ #333333  ██████  深灰 (头像背景)        │
│ #666666  ██████  中灰 (次要文本)        │
│ #999999  ██████  浅灰 (辅助文本)        │
│ #E5E5E5  ██████  极浅灰 (边框)          │
│ #F5F5F5  ██████  背景灰 (hover)         │
│ #FAFAFA  ██████  米白 (主背景)          │
│ #FFFFFF  ██████  纯白 (卡片)            │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ 品牌色 (Brand Color)                    │
├─────────────────────────────────────────┤
│ #DC2626  ██████  品牌红 (主要)          │
│ #B91C1C  ██████  深红 (hover)           │
│ #FEF2F2  ██████  浅红 (背景)            │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ 语义色 (Semantic Colors)                │
├─────────────────────────────────────────┤
│ #22C55E  ██████  成功绿                 │
│ #3B82F6  ██████  信息蓝                 │
│ #F59E0B  ██████  警告橙                 │
│ #EF4444  ██████  危险红                 │
└─────────────────────────────────────────┘
```

#### 色彩使用规则

**文本色**：
```
主要文本: #000000 (纯黑)
- 标题、正文、重要信息

次要文本: #666666 (中灰)
- 副标题、说明文字

辅助文本: #999999 (浅灰)
- 提示、时间戳、元数据

反色文本: #FAFAFA (米白)
- 黑色背景上的文字
```

**背景色**：
```
主背景: #FAFAFA (米白)
- 页面主背景

卡片背景: #FFFFFF (纯白)
- 卡片、对话框

导航背景: #000000 (纯黑)
- 左侧导航栏

Hover 背景: #F5F5F5
- 按钮、列表项 hover 状态
```

**强调色使用场景**：
```
红色 (#DC2626):
✅ 主要操作按钮
✅ Logo、品牌元素
✅ 重要提示边框
✅ 原典文献标识
❌ 大面积背景
❌ 正文文字

蓝色 (#3B82F6):
✅ 信息提示
✅ 链接文字
✅ 古籍库标识
✅ 次要操作按钮
❌ 警告信息
❌ 错误提示
```

### 排版系统

#### 字体族

**UI 字体**（界面文本）：
```
Font Family: Sora
Fallback: PingFang SC → Microsoft YaHei → sans-serif
用途: 标题、按钮、标签、正文
特点: 几何形态、可变字重、清晰易读
```

**数据字体**（等宽）：
```
Font Family: IBM Plex Mono
Fallback: Monaco → Consolas → monospace
用途: 代码、数字、文件名、日期时间
特点: 等宽、高辨识度、专业感
```

**中文字体**：
```
Font Family: PingFang SC
Fallback: Microsoft YaHei → SimSun
用途: 中文标题、正文
特点: 现代、清晰、与 Sora 协调
```

#### 字阶体系

```
┌──────────────────────────────────────────┐
│ 字号      用途          字重    行高      │
├──────────────────────────────────────────┤
│ 48px     页面标题       600     1.2      │
│ 24px     副标题         600     1.3      │
│ 18px     段落标题       600     1.4      │
│ 14px     正文           400     1.5      │
│ 12px     标签说明       400     1.5      │
│ 10px     辅助文字       400     1.4      │
└──────────────────────────────────────────┘
```

#### 字重规范

```
Sora 字重:
100  Thin
200  ExtraLight
300  Light
400  Regular     → 正文、说明
500  Medium
600  SemiBold    → 标题、按钮
700  Bold
800  ExtraBold
900  Black

使用建议:
- 标题: 600 (SemiBold)
- 正文: 400 (Regular)
- 强调: 600 (SemiBold)
- 按钮: 600 (SemiBold)
```

#### 文本样式示例

```css
/* 页面主标题 */
.title {
    font-family: Sora;
    font-size: 48px;
    font-weight: 600;
    line-height: 1.2;
    color: #000000;
    letter-spacing: -0.02em;  /* 紧凑间距 */
}

/* 副标题 */
.subtitle {
    font-family: Sora;
    font-size: 24px;
    font-weight: 600;
    line-height: 1.3;
    color: #000000;
}

/* 正文 */
.body {
    font-family: Sora;
    font-size: 14px;
    font-weight: 400;
    line-height: 1.5;
    color: #000000;
}

/* 数据/等宽 */
.data {
    font-family: IBM Plex Mono;
    font-size: 10px;
    font-weight: 400;
    line-height: 1.4;
    color: #999999;
    letter-spacing: 0.05em;  /* 稍宽间距 */
}
```

### 间距系统

#### 间距尺度

```
基于 4px 基础单位:

xs   = 4px   → 紧密元素间距
sm   = 8px   → 小间距
md   = 16px  → 标准间距
lg   = 24px  → 卡片内边距
xl   = 32px  → 区块间距
2xl  = 48px  → 页面水平边距
3xl  = 64px  → 页面垂直边距
```

#### 应用示例

**卡片内边距**：
```
┌─────────────────────────────────┐
│ 24px padding                    │
│  ┌───────────────────────────┐  │
│  │                           │  │
│  │   Card Content            │  │
│  │                           │  │
│  └───────────────────────────┘  │
│                                 │
└─────────────────────────────────┘
```

**页面布局间距**：
```
┌─────────────────────────────────────┐
│ 64px (top)                          │
│  48px (left/right)                  │
│  ┌───────────────────────────────┐  │
│  │                               │  │
│  │   Section 1                   │  │
│  │                               │  │
│  └───────────────────────────────┘  │
│          32px gap                   │
│  ┌───────────────────────────────┐  │
│  │                               │  │
│  │   Section 2                   │  │
│  │                               │  │
│  └───────────────────────────────┘  │
│ 64px (bottom)                       │
└─────────────────────────────────────┘
```

### 边框与圆角

#### 边框系统

```
Border Width:
1px  → 默认边框（卡片、输入框）
2px  → 强调边框（拖放区、焦点状态）
4px  → 特殊强调（左侧强调条）

Border Style:
solid  → 默认（卡片、按钮）
dashed → 虚线（拖放区域）
none   → 无边框（透明背景）

Border Color:
#E5E5E5  → 默认边框
#000000  → 强调边框
#DC2626  → 品牌色边框（hover、active）
#22C55E  → 成功状态边框
```

#### 圆角规范

```
Japanese-Swiss 设计主要使用 0px 圆角（尖角）

例外情况:
none (0px)   → 默认（卡片、按钮、输入框）
sm (4px)     → Logo
md (6px)     → 用户头像
lg (8px)     → 预留
xl (12px)    → 状态徽章
full (9999px)→ 完全圆形（进度指示器）
```

---

## 组件库

### NavigationRail（导航栏）

#### 设计规范

```
┌────────────────┐
│ [引]  Logo     │ ← 32×32, #DC2626 bg, 6px radius
│                │
│                │   48px vertical space
│                │
│  🏠   Home     │ ← 40×40 button, centered
│  📁   Projects │
│  🕒   History  │
│  ⚙️   Settings │
│                │
│  (stretch)     │
│                │
│  ⚡   Upgrade  │ ← #DC2626 color
│                │   16px vertical space
│  李    User    │ ← 32×32, #333333 bg, 6px radius
└────────────────┘
    64px width
```

#### 样式定义

```python
NavigationRail:
    Width: 64px (fixed)
    Background: #000000
    Padding: 32px (top/bottom), 0px (left/right)

NavButton:
    Size: 40×40 px
    Icon: 18px emoji
    Border-radius: 0px
    States:
        Default:
            Color: #999999
            Background: transparent
        Hover:
            Color: #FAFAFA
            Background: rgba(255, 255, 255, 0.05)
        Active:
            Color: #FAFAFA
            Background: rgba(255, 255, 255, 0.1)

Logo:
    Size: 32×32 px
    Background: #DC2626
    Color: #FAFAFA
    Border-radius: 6px
    Font-size: 18px
    Font-weight: bold

UserAvatar:
    Size: 32×32 px
    Background: #333333
    Color: #FAFAFA
    Border-radius: 6px
    Font-size: 14px
    Font-weight: 500
```

#### 交互行为

```
Hover:
- 按钮背景变亮
- 光标变为 pointer

Click:
- 当前按钮变为 active 状态（白色）
- 其他按钮变为 inactive 状态（灰色）
- 发射 page_changed 信号
- 切换右侧内容区

Tooltip:
- Hover 1 秒后显示工具提示
- 位置：按钮右侧
- 样式：黑色背景，白色文字
```

### UploadCard（上传卡片）

#### 设计规范

```
┌─────────────────────────────────────────────────┐
│ SOURCE DOCUMENTS              0 FILES           │ ← Header
│ 原典文献                                        │
│ Original Ancient Texts • 原书                   │
│                                                 │
│ ┌───────────────────────────────────────────┐   │
│ │                                           │   │ ← Drop Zone
│ │              📁  32px icon                │   │   180px height
│ │         拖放PDF到这里                      │   │
│ │         或点击选择文件                     │   │
│ │                                           │   │
│ └───────────────────────────────────────────┘   │
│                                                 │
│ ✨ Powered by 引典团队                          │ ← Footer
└─────────────────────────────────────────────────┘
  Card: padding 24px, border 1px solid #E5E5E5
```

#### 样式定义

```python
UploadCard:
    Background: #FFFFFF
    Border: 1px solid #E5E5E5
    Border-radius: 0px
    Padding: 24px
    Gap: 16px

Header:
    EN Label:
        Font: IBM Plex Mono 10px
        Color: #999999
        Transform: uppercase

    CN Title:
        Font: Sora 24px 600
        Color: #000000

    Subtitle:
        Font: Sora 14px 400
        Color: accent_color (#DC2626 or #3B82F6)

    File Count:
        Font: IBM Plex Mono 10px
        Color: #999999
        Align: right

DropZone:
    Background: #FAFAFA
    Border: 2px dashed #E5E5E5
    Border-radius: 0px
    Height: 180px
    Cursor: pointer

    States:
        Default:
            Background: #FAFAFA
            Border: 2px dashed #E5E5E5

        Hover:
            Background: #F5F5F5
            Border: 2px dashed #E5E5E5

        Drag Over:
            Background: #F5F5F5
            Border: 2px dashed accent_color

        Files Added:
            Background: #F0FDF4
            Border: 2px solid #22C55E

    Icon: 32px emoji
    Main Text: Sora 14px 400 #000000
    Hint Text: IBM Plex Mono 11px #999999

Footer:
    Font: IBM Plex Mono 11px
    Color: #999999
    Icon: 12px emoji
```

#### 交互行为

```
Drag Enter:
- 检查文件类型（仅 PDF）
- 边框变为强调色
- 背景变亮

Drag Leave:
- 恢复默认状态

Drop:
- 验证文件类型
- 添加到文件列表（去重）
- 更新文件计数
- 发射 files_added 信号
- 显示成功状态（绿色）

Click:
- 打开文件选择对话框
- 筛选 PDF 文件
- 处理选中文件（同 Drop）
```

### BannerMessage（横幅消息）

#### 设计规范

```
┌──────────────────────────────────────────────────┐
│ ████ 引典 - 专注于古籍文献智能分析 • Developed... │ ×
└──────────────────────────────────────────────────┘
  4px red left border
  1px black border
  0px border-radius
```

#### 样式定义

```python
BannerMessage:
    Background: #FFFFFF
    Border: 1px solid #000000
    Border-left: 4px solid #DC2626
    Border-radius: 0px
    Padding: 20px 24px 20px 28px
    Gap: 16px

Message Text:
    Font: Sora 14px 400
    Color: #000000
    Word-wrap: true

Close Button:
    Size: 24×24 px
    Font-size: 20px
    Color: #999999
    Hover: #000000
    Pressed: #DC2626
    Background: transparent
    Cursor: pointer

Variants:
    Info: border-left #3B82F6
    Success: border-left #22C55E
    Warning: border-left #F59E0B
    Danger: border-left #EF4444
```

#### 动画

```
Fade In:
    Duration: 200ms
    Easing: InOutCubic
    Property: opacity (0.0 → 1.0)

Fade Out:
    Duration: 200ms
    Easing: InOutCubic
    Property: opacity (1.0 → 0.0)
    OnComplete: hide widget
```

### 按钮系统

#### 按钮类型

**主要按钮（Primary）**：
```python
Background: #DC2626
Color: #FAFAFA
Font: Sora 14px 600
Border: none
Border-radius: 0px
Padding: 0px 48px
Height: 48px

States:
    Hover: #B91C1C
    Pressed: #B91C1C
    Disabled: #CCCCCC
```

**次要按钮（Secondary）**：
```python
Background: transparent
Color: #DC2626
Font: Sora 14px 600
Border: 1px solid #DC2626
Border-radius: 0px
Padding: 0px 48px
Height: 48px

States:
    Hover:
        Background: #DC2626
        Color: #FAFAFA
    Pressed: same as hover
    Disabled: opacity 0.5
```

**图标按钮（Icon）**：
```python
Size: 36×36 px
Background: transparent
Border: none
Border-radius: 0px
Icon: 18px

States:
    Hover: background #F5F5F5
    Pressed: background #E5E5E5
```

---

## 设计模式

### 页面布局模式

#### 标准页面布局

```
┌─────────────────────────────────────────────────┐
│ [Navigation Rail 64px]  [Content Area 1376px]  │
│                                                 │
│                         ┌────────────────────┐  │
│                         │ 64px top padding   │  │
│                         │ 48px side padding  │  │
│                         │                    │  │
│                         │  Title (48px)      │  │
│                         │                    │  │
│                         │  Content Section   │  │
│                         │  32px gap          │  │
│                         │  Content Section   │  │
│                         │                    │  │
│                         │ 64px bottom padding│  │
│                         └────────────────────┘  │
└─────────────────────────────────────────────────┘
```

#### 双列卡片布局

```
┌──────────────────────────────────────────────┐
│  Title                                       │
│                                              │
│  ┌────────────────┐    ┌────────────────┐   │
│  │                │    │                │   │
│  │   Card 1       │    │   Card 2       │   │
│  │   (Source)     │    │   (Target)     │   │
│  │                │    │                │   │
│  └────────────────┘    └────────────────┘   │
│         48px gap                             │
└──────────────────────────────────────────────┘
```

#### 列表布局

```
┌──────────────────────────────────────────────┐
│  Title                    [Action Button]    │
│                                              │
│  ┌────────────────────────────────────────┐  │
│  │ List Item 1                            │  │
│  └────────────────────────────────────────┘  │
│                 16px gap                     │
│  ┌────────────────────────────────────────┐  │
│  │ List Item 2                            │  │
│  └────────────────────────────────────────┘  │
│                 16px gap                     │
│  ┌────────────────────────────────────────┐  │
│  │ List Item 3                            │  │
│  └────────────────────────────────────────┘  │
└──────────────────────────────────────────────┘
```

### 表单模式

#### 输入表单

```
┌────────────────────────────────────────┐
│  Label (Sora 14px 600)                 │
│  ┌──────────────────────────────────┐  │
│  │ Input field                      │  │
│  └──────────────────────────────────┘  │
│  Hint text (IBM Plex Mono 11px)       │
│                                        │
│         16px gap                       │
│                                        │
│  Label                                 │
│  ┌──────────────────────────────────┐  │
│  │ Input field                      │  │
│  └──────────────────────────────────┘  │
│                                        │
│  [Cancel]  [Submit]                    │
└────────────────────────────────────────┘
```

### 反馈模式

#### 进度指示

```
Processing Stage: OCR识别

Progress Bar:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
45% complete

Status Text:
OCR识别: 45% (9/20)
Font: Sora 14px 400
Color: #000000
```

#### 成功/错误反馈

```
Success:
✓ 处理完成！发现 156 个匹配
Color: #22C55E
Font: Sora 14px 400

Error:
✗ 处理失败：文件格式错误
Color: #EF4444
Font: Sora 14px 400
```

### 空状态模式

```
┌────────────────────────────────────────┐
│                                        │
│            (Icon 48px)                 │
│                                        │
│      暂无项目                          │
│      点击右上角的「+ 新建项目」开始    │
│                                        │
│      Font: Sora 14px 400               │
│      Color: #999999                    │
│      Align: center                     │
│                                        │
└────────────────────────────────────────┘
```

---

## 无障碍访问

### 颜色对比度

所有文本-背景组合符合 **WCAG 2.1 AA 级别**要求（对比度 ≥ 4.5:1）：

```
主要文本对比度:
#000000 on #FAFAFA → 19.8:1 ✅ AAA
#000000 on #FFFFFF → 21:1 ✅ AAA
#666666 on #FFFFFF → 5.74:1 ✅ AA
#999999 on #FFFFFF → 2.85:1 ❌ (仅用于辅助文字)

按钮对比度:
#FAFAFA on #DC2626 → 5.1:1 ✅ AA
#FFFFFF on #3B82F6 → 4.8:1 ✅ AA
#000000 on #22C55E → 7.2:1 ✅ AAA
```

### 键盘导航

所有交互元素支持键盘访问：

```
Tab: 在可聚焦元素间移动
Shift+Tab: 反向移动
Enter/Space: 激活按钮、链接
Esc: 关闭对话框、取消操作
Arrow Keys: 在列表中导航
```

### 焦点指示

```
Focus State:
Border: 2px solid #DC2626
Outline: none (避免双重边框)
Box-shadow: 0 0 0 4px rgba(220, 38, 38, 0.1)

Example:
button:focus {
    border: 2px solid #DC2626;
    box-shadow: 0 0 0 4px rgba(220, 38, 38, 0.1);
    outline: none;
}
```

### ARIA 标签

```python
# 导航按钮
button.setToolTip("主页")
button.setAccessibleName("导航到主页")

# 上传区域
drop_zone.setAccessibleDescription("拖放PDF文件或点击选择")

# 状态信息
status_label.setAccessibleName("处理状态")
```

### 最小触摸目标

所有交互元素不小于 **40×40 px**（推荐）：

```
✅ NavButton: 40×40 px
✅ Close button: 24×24 px (在对话框中可接受)
✅ Primary button: 48px height
✅ Icon button: 36×36 px (可接受)
```

---

## 实现指南

### 快速开始

#### 1. 引入样式系统

```python
from ui.styles.theme_manager import ThemeManager
from ui.styles import fonts

# 初始化主题
theme = ThemeManager()

# 初始化字体
fonts.setup_application_fonts(app)
```

#### 2. 使用颜色

```python
# 获取颜色
bg_color = theme.get_color('bg-card')
text_color = theme.get_color('text-primary')

# 应用到组件
widget.setStyleSheet(f"""
    QWidget {{
        background-color: {bg_color};
        color: {text_color};
    }}
""")
```

#### 3. 使用字体

```python
# 获取字体
title_font = fonts.font_title()
body_font = fonts.font_body()
data_font = fonts.font_data()

# 应用到组件
label.setFont(title_font)
```

### 创建新组件

#### 组件模板

```python
from PyQt6.QtWidgets import QFrame, QVBoxLayout
from ui.styles.theme_manager import ThemeManager
from ui.styles import fonts

class MyComponent(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.theme = ThemeManager()
        self._init_ui()
        self._apply_styles()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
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
```

### 响应式设计

#### 窗口最小尺寸

```python
window.setMinimumSize(1440, 900)
```

#### 自适应布局

```python
layout = QHBoxLayout()

# 固定宽度组件
sidebar.setFixedWidth(64)
layout.addWidget(sidebar)

# 自适应宽度组件
content.setSizePolicy(
    QSizePolicy.Policy.Expanding,
    QSizePolicy.Policy.Expanding
)
layout.addWidget(content, 1)  # stretch factor = 1
```

### 动画实现

```python
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve

# 淡入淡出
animation = QPropertyAnimation(widget, b"windowOpacity")
animation.setDuration(200)
animation.setStartValue(0.0)
animation.setEndValue(1.0)
animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
animation.start()
```

---

## 设计检查清单

### 新组件设计

- [ ] 使用 0px 圆角（除非有特殊理由）
- [ ] 使用主题管理器获取颜色
- [ ] 使用 4px 基础间距单位
- [ ] 文本使用 Sora 或 IBM Plex Mono 字体
- [ ] 确保文本对比度 ≥ 4.5:1
- [ ] 所有交互元素 ≥ 40px 触摸目标
- [ ] 支持键盘导航
- [ ] 提供清晰的焦点指示
- [ ] Hover 状态有视觉反馈
- [ ] 动画时长 200-300ms

### 页面设计

- [ ] 页面内边距：48px (左右), 64px (上下)
- [ ] 区块间距：32px
- [ ] 卡片间距：16px
- [ ] 标题使用 Sora 48px 600
- [ ] 主色调为黑白灰
- [ ] 强调色使用红色或蓝色
- [ ] 留白充足，不拥挤
- [ ] 元素对齐到网格
- [ ] 空状态有友好提示

---

## 参考资源

### 设计灵感

- **Swiss Design**: [swissdesignawards.ch](https://www.swissdesignawards.ch/)
- **Japanese Design**: [ndl.go.jp/typography](https://www.ndl.go.jp/)
- **Material Design 3**: [m3.material.io](https://m3.material.io/)

### 字体资源

- **Sora**: [Google Fonts - Sora](https://fonts.google.com/specimen/Sora)
- **IBM Plex Mono**: [IBM Plex](https://www.ibm.com/plex/)

### 工具

- **Color Contrast Checker**: [webaim.org/resources/contrastchecker](https://webaim.org/resources/contrastchecker/)
- **Figma**: 用于设计稿
- **PyQt6 Designer**: UI 原型

---

**Designed with precision by 引典团队**

**版本**: v2.0
**最后更新**: 2024
**文档状态**: Living Document
