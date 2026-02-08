# History Page Visual Reference

## Full Page Layout

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                         [48px left margin]                                   │
│  [64px top margin]                                                            │
│                                                                               │
│  处理历史 (48px Sora #000000)                                 [刷新] button   │
│                                                                               │
│  [32px gap]                                                                   │
│                                                                               │
│  [全部]  [已完成]  [失败]   ← filter buttons                                 │
│                                                                               │
│  [spacing]                                                                    │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                                                                       │   │
│  │  Project Name 01                          [已完成]                   │   │
│  │  总匹配: 45   高置信: 30   中置信: 10   低置信: 5                    │   │
│  │  完成于 2026-02-05 14:30                                             │   │
│  │  [查看报告]                                                           │   │
│  │                                                                       │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                               │
│  [16px gap]                                                                   │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                                                                       │   │
│  │  Project Name 02                          [已完成]                   │   │
│  │  总匹配: 23   高置信: 15   中置信: 6   低置信: 2                     │   │
│  │  完成于 2026-02-04 10:15                                             │   │
│  │  [查看报告]                                                           │   │
│  │                                                                       │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                               │
│  [16px gap]                                                                   │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                                                                       │   │
│  │  Project Name 03                          [失败]                     │   │
│  │  总匹配: 0                                                            │   │
│  │  完成于 2026-02-03 16:45                                             │   │
│  │                                                                       │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                               │
│  [scrollable content...]                                                      │
│                                                                               │
│  [64px bottom margin]                                                         │
│                         [48px right margin]                                   │
└──────────────────────────────────────────────────────────────────────────────┘
```

## History Card Detailed Layout

```
┌────────────────────────────────────────────────────────────────────┐
│ [16px padding]                                                     │
│ [12px padding]                                                     │
│                                                                    │
│  Project Name 01 (14px Sora, #000000)          [已完成] badge     │
│                                                 (10px, pill)       │
│  [8px gap]                                                         │
│                                                                    │
│  总匹配: 45    高置信: 30    中置信: 10    低置信: 5              │
│  (10px IBM Plex Mono)                                              │
│   #374151      #22C55E       #F59E0B         #6B7280              │
│                                                                    │
│  [8px gap]                                                         │
│                                                                    │
│  完成于 2026-02-05 14:30 (10px, #999999)                           │
│                                                                    │
│  [8px gap]                                                         │
│                                                                    │
│  [查看报告] button (32px height, blue bg)                          │
│                                                                    │
│ [12px padding]                                                     │
│ [16px padding]                                                     │
└────────────────────────────────────────────────────────────────────┘
                      140px fixed height
```

## Status Badge Variations

### Completed Badge
```
┌──────────────┐
│   已完成      │  ← Background: #DEF7EC (light green)
│              │  ← Text: #047857 (dark green)
└──────────────┘  ← Border radius: 12px
   24px height
```

### Failed Badge
```
┌──────────────┐
│    失败      │  ← Background: #FEE2E2 (light red)
│              │  ← Text: #DC2626 (red)
└──────────────┘  ← Border radius: 12px
   24px height
```

### Unprocessed Badge
```
┌──────────────┐
│   未处理      │  ← Background: #F3F4F6 (light gray)
│              │  ← Text: #6B7280 (gray)
└──────────────┘  ← Border radius: 12px
   24px height
```

## Filter Buttons

### Active State
```
┌──────────┐
│   全部   │  ← Background: primary-blue (#3B82F6)
│          │  ← Text: white (#FFFFFF)
└──────────┘  ← Border: none
  32px height
```

### Inactive State
```
┌──────────┐
│  已完成  │  ← Background: transparent
│          │  ← Text: #6B7280 (gray)
└──────────┘  ← Border: 1px solid #D1D5DB
  32px height
```

### Hover State (Inactive)
```
┌──────────┐
│   失败   │  ← Background: #F3F4F6 (light gray)
│          │  ← Text: #6B7280 (gray)
└──────────┘  ← Border: 1px solid #D1D5DB
  32px height
```

## View Report Button

### Normal State
```
┌───────────────┐
│   查看报告    │  ← Background: primary-blue (#3B82F6)
│               │  ← Text: white (#FFFFFF)
└───────────────┘  ← Padding: 0 16px
   32px height
```

### Hover State
```
┌───────────────┐
│   查看报告    │  ← Background: darker blue (#2563EB)
│               │  ← Text: white (#FFFFFF)
└───────────────┘  ← Padding: 0 16px
   32px height
```

## Card Hover Effect

### Normal State
```
┌──────────────────────────────────────────────┐
│                                              │  ← Background: #FFFFFF
│  Project Name                                │  ← Border: 1px solid #E5E5E5
│                                              │  ← Border radius: 0px
└──────────────────────────────────────────────┘
```

### Hover State
```
┌══════════════════════════════════════════════┐
│                                              │  ← Background: #F8FAFC (subtle)
│  Project Name                                │  ← Border: 1px solid primary-blue
│                                              │  ← Border radius: 0px
└══════════════════════════════════════════════┘
```

## Empty State

```
                    [centered vertically]

                         📋
                    (64px emoji)

                    暂无历史记录
                  (14px Sora, #999999)

         完成项目处理后，历史记录将显示在这里
                  (14px Sora, #999999)

                    [centered vertically]
```

## Color Reference Chart

### Semantic Colors
```
Success:  ███ #22C55E  (Green)
Warning:  ███ #F59E0B  (Orange)
Error:    ███ #DC2626  (Red)
Info:     ███ #3B82F6  (Blue)
```

### UI Colors
```
Background:     ███ #FAFAFA  (Warm white)
Card:           ███ #FFFFFF  (Pure white)
Primary Text:   ███ #000000  (Black)
Secondary Text: ███ #374151  (Dark gray)
Muted Text:     ███ #6B7280  (Gray)
Border:         ███ #E5E5E5  (Light gray)
Hover:          ███ #F8FAFC  (Subtle blue-gray)
```

## Typography Scale

```
48px  ████████  Page Title (Sora, 600)
24px  ████      Section Heading (Sora, 600)
18px  ███       Subheading (Sora, 600)
14px  ██        Body / Buttons (Sora, 400/600)
12px  █         Caption (Sora, 400)
10px  ▓         Small / Data (IBM Plex Mono, 400)
```

## Spacing Scale

```
64px  ████████  Page vertical margins
48px  ██████    Page horizontal margins
32px  ████      Section gaps
24px  ███       Sub-section gaps
16px  ██        Card gaps / Card padding H
12px  █▓        Card padding V
8px   █         Element gaps within card
```

## Interaction Map

```
┌─────────────────────────────────────────────────────┐
│                                                     │
│  处理历史                          [刷新] ←──── Click: refresh_history()
│                                                     │
│  [全部] [已完成] [失败] ←──────────────── Click: _filter_projects()
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │ Project A                    [已完成]        │  │
│  │                                              │  │
│  │ [查看报告] ←────────────────────────────── Click: emit report_requested
│  └──────────────────────────────────────────────┘  │
│         ↑                                           │
│         └─────────────────── Hover: change border & bg
│                                                     │
└─────────────────────────────────────────────────────┘
```

## Responsive Behavior

### Minimum Width
```
┌────────────────────────────────┐
│ 处理历史            [刷新]     │  ← 800px minimum
│ [全部] [已完成] [失败]         │
│ ┌────────────────────────────┐ │
│ │ Project Name  [已完成]     │ │  ← Card adapts
│ │ Stats...                   │ │
│ │ Date...                    │ │
│ │ [查看报告]                 │ │
│ └────────────────────────────┘ │
└────────────────────────────────┘
```

### Maximum Width
```
┌────────────────────────────────────────────────────────────────────┐
│ 处理历史                                            [刷新]         │  ← Unlimited
│ [全部] [已完成] [失败]                                             │
│ ┌────────────────────────────────────────────────────────────────┐ │
│ │ Project Name                                    [已完成]       │ │
│ │ Stats spread across...                                        │ │
│ │ Date...                                                       │ │
│ │ [查看报告]                                                     │ │
│ └────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────┘
```

## Shadow & Depth

Currently no shadows are used (flat design), but if needed:

```
Card normal:  No shadow (flat)
Card hover:   box-shadow: 0 1px 3px rgba(0,0,0,0.1)  (subtle)
Button:       No shadow
Modal:        box-shadow: 0 4px 12px rgba(0,0,0,0.15) (if dialogs added)
```

## Z-Index Layers

```
Layer 4: Modal dialogs      (z-index: 1000)
Layer 3: Dropdowns          (z-index: 100)
Layer 2: Sticky headers     (z-index: 10)
Layer 1: Cards              (z-index: 1)
Layer 0: Page background    (z-index: 0)
```

## Animation Timing (if added)

```
Fast:    150ms  (Button hover)
Normal:  250ms  (Card hover, fade in)
Slow:    400ms  (Page transitions)

Easing:  ease-out (for most animations)
```

## Accessibility Labels

```
Button:  aria-label="刷新历史记录"
Filter:  aria-label="筛选项目状态"
Card:    aria-label="项目 {name} - {status}"
Badge:   aria-label="状态: {status_text}"
```

This visual reference provides a complete guide to implementing or understanding the History Page design.
