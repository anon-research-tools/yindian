# History Page Documentation

## Overview

The History Page displays processing history and statistics for all projects in the system. It follows the Japanese-Swiss design system with clean typography, sharp corners, and minimal ornamentation.

## File Location

```
/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/pages/history_page.py
```

## Components

### 1. HistoryPage (Main Widget)

Main container for the history view.

**Key Features:**
- Title: "历史记录" (48px Sora, #000000)
- Filter dropdown (全部/已完成/失败)
- Refresh button
- Scrollable list of history cards
- Empty state when no history exists

**Methods:**
```python
refresh_history()  # Reload history from ProjectManager
_on_view_report(project)  # Open HTML report in browser
_on_rerun(project)  # Reset project and allow re-processing
```

### 2. HistoryCard (Card Widget)

Individual card displaying project history.

**Structure:**
```
┌─────────────────────────────────────────────────────┐
│ ● Project Name              2小时前                  │
│   处理页数: 45  匹配数: 23  状态: 已完成             │
│   高: 15  中: 6  低: 2                [查看报告]     │
│                                      [重新处理]      │
└─────────────────────────────────────────────────────┘
```

**Status Colors:**
- Success: #22C55E (green)
- Failed: #EF4444 (red)
- In Progress: #3B82F6 (blue)

## Design System

### Colors
```python
bg-main: #FAFAFA        # Page background
bg-card: #FFFFFF        # Card background
text-primary: #000000   # Titles
text-secondary: #666666 # Body text
text-muted: #999999     # Captions
border-default: #E5E5E5 # Card borders
```

### Typography
```python
Title: font_title()     # 48px Sora, weight 600
Heading: font_heading() # 18px Sora, weight 600
Body: font_body()       # 14px Sora, weight 400
Caption: font_caption() # 12px Sora, weight 400
```

### Spacing
```python
Page margins: 48px horizontal, 64px vertical
Card gap: 16px
Card padding: 24px horizontal, 16px vertical
Border radius: 0px (sharp corners, per Japanese-Swiss design)
```

## Data Source

History is loaded from `ProjectManager.list_projects()`:

```python
from models.project import ProjectManager

project_manager = ProjectManager()
projects = project_manager.list_projects()  # Returns List[Project]
```

Each `Project` object contains:
- `name`: Project name
- `created_at`, `updated_at`: ISO timestamps
- `status`: ProjectStatus enum (NEW, COMPLETED, ERROR, etc.)
- `total_pages`: Number of pages processed
- `total_matches`: Total number of matches found
- `high_confidence_count`, `medium_confidence_count`, `low_confidence_count`
- `output_dir`: Directory containing HTML reports

## Features

### Filter
- **全部**: Show all projects
- **已完成**: Show only completed projects
- **失败**: Show only failed projects

### Actions
- **查看报告**: Opens HTML report in default browser (only visible if report exists)
- **重新处理**: Resets project status to NEW and clears statistics
- **刷新**: Reloads project list from disk

### Timestamp Display
Smart relative timestamps:
- "刚刚" (just now) - less than 1 minute
- "X分钟前" - less than 1 hour
- "X小时前" - today
- "昨天" - yesterday
- "X天前" - within a week
- "YYYY-MM-DD" - older

## Empty State

When no projects exist:
```
          📋
    还没有处理历史
完成第一个项目后，历史记录会显示在这里
```

## Integration Example

```python
from PyQt6.QtWidgets import QMainWindow
from ui.pages import HistoryPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.history_page = HistoryPage()
        self.setCentralWidget(self.history_page)
```

## Testing

Run the test script:
```bash
cd /Users/lizhouyuan/PycharmProjects/深度學習/17\ 文本引文自动匹配/software
python test_history_page.py
```

## Accessibility

- All interactive elements have cursor: pointer
- Semantic status colors (green=success, red=error, blue=in-progress)
- Clear visual hierarchy with font sizes and weights
- Adequate spacing (minimum 16px between cards)
- Status indicators use both color AND text labels

## Performance Considerations

- **Lazy loading**: Cards are only created for filtered/visible projects
- **Efficient refresh**: Only recreates cards when filter changes or refresh is called
- **Memory management**: Uses `deleteLater()` to properly dispose of removed cards

## Future Enhancements

Potential improvements (not currently implemented):
- [ ] Date range picker for filtering
- [ ] Export history to CSV/JSON
- [ ] Detailed statistics charts
- [ ] Search/filter by project name
- [ ] Sort by date, name, or match count
- [ ] Pagination for large history lists

## Dependencies

```python
# UI Framework
from PyQt6.QtWidgets import ...
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QUrl

# Project modules
from models.project import Project, ProjectManager, ProjectStatus
from ui.styles.fonts import font_title, font_heading, font_body, font_caption
from ui.styles.theme_manager import ThemeManager
from core.logging_config import get_logger
```

## File Structure

```
ui/pages/
├── __init__.py           # Exports HistoryPage
├── history_page.py       # Main implementation
└── HISTORY_PAGE_README.md # This file
```

## Notes

- The page automatically refreshes on initialization
- Report viewing requires HTML files in `project.output_dir`
- Re-run confirmation dialog prevents accidental data loss
- All operations are logged via `core.logging_config`
