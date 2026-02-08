# History Page Component Specifications

## Visual Layout

```
┌─────────────────────────────────────────────────────────────────────────┐
│  [48px margin]                                                          │
│                                                                         │
│  历史记录 (48px Sora)              筛选: [Dropdown] [刷新]              │
│  [32px gap]                                                             │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ ● Project A            2小时前                                   │   │
│  │   处理页数: 45  匹配数: 23  状态: 已完成        [查看报告]      │   │
│  │   高: 15  中: 6  低: 2                          [重新处理]      │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│  [16px gap]                                                             │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ ● Project B            昨天                                      │   │
│  │   处理页数: 32  匹配数: 15  状态: 已完成        [查看报告]      │   │
│  │   高: 10  中: 3  低: 2                          [重新处理]      │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│  [16px gap]                                                             │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ ● Project C            3天前                                     │   │
│  │   处理页数: 28  匹配数: 8   状态: 已完成        [查看报告]      │   │
│  │   高: 5  中: 2  低: 1                           [重新处理]      │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  [64px margin]                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Component Tree

```
HistoryPage (QWidget)
├── QVBoxLayout
    ├── Header (QHBoxLayout)
    │   ├── Title (QLabel) - "历史记录"
    │   ├── Stretch
    │   ├── Filter Label (QLabel) - "筛选:"
    │   ├── Filter Combo (QComboBox)
    │   └── Refresh Button (QPushButton)
    │
    ├── Scroll Area (QScrollArea)
    │   └── Cards Container (QWidget)
    │       └── Cards Layout (QVBoxLayout)
    │           ├── HistoryCard (QFrame) [multiple]
    │           └── Stretch
    │
    └── Empty State (QWidget) [conditional]
        └── QVBoxLayout
            ├── Icon (QLabel) - "📋"
            ├── Message (QLabel)
            └── Hint (QLabel)
```

## HistoryCard Component

```
HistoryCard (QFrame)
└── QHBoxLayout [padding: 24h, 16v]
    ├── Status Container (QVBoxLayout)
    │   └── Status Indicator (QFrame) [12x12, colored circle]
    │
    ├── Info Layout (QVBoxLayout) [flex: 1]
    │   ├── Header Layout (QHBoxLayout)
    │   │   ├── Name Label (QLabel) [18px Sora, #000000]
    │   │   ├── Timestamp Label (QLabel) [12px Sora, #999999]
    │   │   └── Stretch
    │   │
    │   ├── Stats Layout (QHBoxLayout)
    │   │   ├── Files Label (QLabel)
    │   │   ├── Matches Label (QLabel)
    │   │   ├── Status Label (QLabel)
    │   │   └── Stretch
    │   │
    │   └── Confidence Layout (QHBoxLayout) [conditional]
    │       ├── High Label (QLabel) [green]
    │       ├── Medium Label (QLabel) [orange]
    │       ├── Low Label (QLabel) [gray]
    │       └── Stretch
    │
    └── Actions Layout (QVBoxLayout)
        ├── View Report Button (QPushButton) [conditional]
        └── Re-run Button (QPushButton)
```

## Color Palette Reference

### Status Colors
| Status | Color | Hex Code | Usage |
|--------|-------|----------|-------|
| Completed | Green | #22C55E | Status indicator, high confidence |
| Failed | Red | #EF4444 | Status indicator, errors |
| In Progress | Blue | #3B82F6 | Status indicator, processing |
| Warning | Orange | #F59E0B | Medium confidence |

### UI Colors
| Element | Color | Hex Code |
|---------|-------|----------|
| Page Background | Warm White | #FAFAFA |
| Card Background | Pure White | #FFFFFF |
| Primary Text | Black | #000000 |
| Secondary Text | Gray | #666666 |
| Muted Text | Light Gray | #999999 |
| Border | Light Gray | #E5E5E5 |
| Brand Red | Red | #DC2626 |
| Brand Red Hover | Dark Red | #B91C1C |

## Typography Scale

| Element | Font | Size | Weight | Color |
|---------|------|------|--------|-------|
| Page Title | Sora | 48px | 600 | #000000 |
| Card Project Name | Sora | 18px | 600 | #000000 |
| Card Stats | Sora | 14px | 400 | #666666 |
| Card Timestamp | Sora | 12px | 400 | #999999 |
| Confidence Labels | Sora | 12px | 400 | Status Color |
| Buttons | Sora | 14px | 400/600 | Varies |
| Empty State Title | Sora | 18px | 600 | #999999 |
| Empty State Body | Sora | 14px | 400 | #999999 |

## Spacing System

| Element | Value | Usage |
|---------|-------|-------|
| Page Margin H | 48px | Left/Right page margins |
| Page Margin V | 64px | Top/Bottom page margins |
| Section Gap | 32px | Between header and content |
| Card Gap | 16px | Between history cards |
| Card Padding H | 24px | Left/Right card padding |
| Card Padding V | 16px | Top/Bottom card padding |
| Element Spacing | 8-24px | Between elements in card |

## Interaction States

### Buttons
| State | Style |
|-------|-------|
| Default | White background, gray border |
| Hover | Light gray background (#F5F5F5) |
| Pressed | Gray background (#E9ECEF) |
| Disabled | Gray background, gray text |

### Secondary Button (View Report, Refresh)
| State | Style |
|-------|-------|
| Default | Transparent, red border (#DC2626) |
| Hover | Red background (#DC2626), white text |
| Pressed | Dark red background (#B91C1C) |

### Primary Button (Re-run)
| State | Style |
|-------|-------|
| Default | White background, gray border |
| Hover | Light gray background |
| Pressed | Gray background |

## Responsive Behavior

### Card Layout
- **Width**: Expands to fill container
- **Min Height**: 120px
- **Max Width**: None (fills parent)

### Button Layout
- **Width**: Fixed 100px
- **Height**: Auto (minimum 32px)
- **Alignment**: Right side, vertically centered

### Text Wrapping
- Project names: No wrap, may need ellipsis for very long names
- Stats: Single line, horizontal layout
- Timestamps: No wrap

## Animation Guidelines

Currently no animations, but potential enhancements:
- Card fade-in on load
- Smooth scroll on filter change
- Button hover transitions (150ms)
- Status indicator pulse for in-progress items

## Accessibility

### Keyboard Navigation
- Tab order: Filter dropdown → Refresh button → Card buttons
- Enter/Space: Activate buttons
- Arrow keys: Navigate dropdown options

### Screen Reader Labels
- Status indicators: Use aria-label with status text
- Buttons: Clear action names
- Timestamps: Include full date in aria-label

### Color Contrast
All text meets WCAG AA standards:
- Black on white: 21:1 (AAA)
- #666666 on white: 5.74:1 (AA)
- #999999 on white: 2.85:1 (large text only)

## Code Example

### Creating a History Page
```python
from ui.pages import HistoryPage

# In your main window
history_page = HistoryPage()
layout.addWidget(history_page)
```

### Handling Events
```python
# Connect signals (already done internally)
card.view_report_clicked.connect(lambda p: print(f"View {p.name}"))
card.rerun_clicked.connect(lambda p: print(f"Rerun {p.name}"))
```

### Programmatic Refresh
```python
# Refresh the history list
history_page.refresh_history()
```

## Testing Checklist

- [ ] Empty state shows when no projects exist
- [ ] Cards display correct project information
- [ ] Status colors match project status
- [ ] Timestamps format correctly
- [ ] Filter dropdown works (all/completed/failed)
- [ ] Refresh button reloads project list
- [ ] View report opens HTML file in browser
- [ ] Re-run shows confirmation dialog
- [ ] Re-run resets project status correctly
- [ ] Confidence breakdown shows only for completed projects
- [ ] View report button hidden if no reports exist
- [ ] Buttons have proper cursor (pointer)
- [ ] Card layout responsive to window resize
- [ ] Scroll works with many projects
- [ ] Long project names don't break layout

## Known Limitations

1. No pagination - all history loaded at once (may be slow with 100+ projects)
2. No search functionality
3. No sort options (only sorted by date descending)
4. Re-run doesn't automatically start processing (just resets status)
5. Can only view first HTML report if multiple exist
6. Timestamp assumes local timezone

## Future Enhancements

### Phase 1 - UX Improvements
- Add search/filter by project name
- Add sort options (name, date, matches)
- Add delete project option
- Show processing progress for in-progress projects

### Phase 2 - Data Visualization
- Add mini charts for confidence distribution
- Show processing time statistics
- Add success rate overview card

### Phase 3 - Performance
- Implement virtual scrolling for large lists
- Add pagination (20 items per page)
- Cache project thumbnails

### Phase 4 - Advanced Features
- Export history to CSV/JSON
- Compare two projects side-by-side
- Duplicate project with same settings
- Batch operations (delete multiple, export multiple)
