# Projects Page

## Overview

The **Projects Page** is a full-screen UI component that displays all available projects in a responsive grid layout following the Japanese-Swiss design system.

## File Location

```
/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/pages/projects_page.py
```

## Design Specifications

### Layout
- **Background**: #FAFAFA (warm off-white)
- **Margins**: 48px horizontal, 64px vertical
- **Grid**: 3-column responsive grid
- **Gap**: 24px between cards
- **Border Radius**: 0px (sharp corners - Japanese-Swiss style)

### Typography
- **Page Title**: 48px Sora, #000000, 600 weight
- **Card Title**: 18px Sora, #000000, 600 weight
- **Body Text**: 14px Sora, #000000, 400 weight
- **Caption**: 12px Sora, #666666, 400 weight

### Colors
- **Card Background**: #FFFFFF
- **Card Border**: #E5E5E5
- **Card Border Hover**: #000000
- **Primary Button**: #DC2626 (brand red)
- **Primary Button Hover**: #B91C1C
- **Status Badges**: Success (#22C55E), Info (#3B82F6), Danger (#EF4444)

## Components

### 1. ProjectCard

Individual project card displaying:
- Project name (heading)
- Status badge (new/extracting/ocr_running/indexing/matching/completed/error)
- Creation date (formatted)
- Document counts (source and target)
- Match count (if available)
- Action buttons (Open, Delete)

**Interactions**:
- Click anywhere on card → Opens project
- Click "打开" button → Opens project
- Click "删除" button → Confirms and deletes project
- Hover → Border changes to black (#000000)

### 2. EmptyState

Displayed when no projects exist:
- Icon/illustration (📁)
- Message: "暂无项目"
- Description: "创建一个新项目开始处理文档"
- Create button: "+ 新建项目"

### 3. ProjectsPage

Main container with:
- Header (title + new project button)
- Scrollable grid of project cards
- Empty state (conditionally shown)

## Integration

### Import

```python
from ui.pages.projects_page import ProjectsPage
from models.project import ProjectManager
```

### Basic Usage

```python
# Create page with default project manager
page = ProjectsPage()

# Or provide custom project manager
project_manager = ProjectManager(root_dir="/custom/path")
page = ProjectsPage(project_manager=project_manager)

# Connect signals
page.project_selected.connect(on_project_selected)
page.project_deleted.connect(on_project_deleted)

# Show page
page.show()
```

### Signals

```python
# Emitted when user opens/selects a project
project_selected = pyqtSignal(Project)

# Emitted when user deletes a project
project_deleted = pyqtSignal(str)  # project_id
```

### Methods

```python
# Refresh project list (reload from disk)
page.refresh_projects()

# Internal methods (called automatically)
page._on_new_project()          # Opens new project dialog
page._on_open_project(project_id)  # Opens selected project
page._on_delete_project(project_id)  # Deletes project with confirmation
```

## Data Integration

### ProjectManager

Uses `models.project.ProjectManager` to:
- Load all projects: `list_projects()`
- Create project: `create_project(name)`
- Delete project: `delete_project(project)`
- Load single project: `load_project(project_dir)`

### DocumentManager

Used in `ProjectCard` to:
- Count source documents: `get_documents_by_type(DocumentType.SOURCE)`
- Count target documents: `get_documents_by_type(DocumentType.TARGET)`

## Testing

Run the test script:

```bash
cd /Users/lizhouyuan/PycharmProjects/深度學習/17\ 文本引文自动匹配/software
python test_projects_page.py
```

## Accessibility

- **Keyboard Navigation**: All buttons support keyboard focus and Enter/Space activation
- **Mouse Cursor**: Pointer cursor on interactive elements
- **Visual Feedback**: Hover states on all clickable areas
- **Color Contrast**: WCAG AA compliant (4.5:1 for normal text)

## Performance

- **Lazy Loading**: Project cards created only when needed
- **Efficient Refresh**: Clears and rebuilds grid without memory leaks
- **Responsive Grid**: Adjusts to window size (3 columns default)

## Code Structure

```
ProjectsPage (QWidget)
├── Header
│   ├── Title (QLabel)
│   └── New Project Button (QPushButton)
├── Scroll Area (QScrollArea)
│   └── Cards Container (QWidget)
│       └── Grid Layout (QGridLayout)
│           └── ProjectCard × N (QFrame)
│               ├── Header (name + status)
│               ├── Info (date, counts)
│               └── Actions (open, delete)
└── Empty State (QWidget)
    ├── Icon
    ├── Message
    └── Create Button
```

## Future Enhancements

- [ ] Search/filter bar
- [ ] Sort options (name, date, status)
- [ ] Grid/list view toggle
- [ ] Batch operations (select multiple)
- [ ] Export project functionality
- [ ] Project templates
- [ ] Duplicate project
- [ ] Archive/restore projects

## Notes

- Sharp corners (0px border-radius) follow Japanese-Swiss design principles
- Red accent (#DC2626) used consistently for primary actions
- Empty state provides clear call-to-action
- Confirmation dialog prevents accidental deletions
- Auto-opens project after creation for smooth workflow
