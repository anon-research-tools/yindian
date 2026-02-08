# Projects Page Integration Guide

## Quick Integration into Main Window

This guide shows how to integrate the Projects Page into your main application window.

## Step 1: Import the Component

```python
from ui.pages.projects_page import ProjectsPage
from models.project import Project, ProjectManager
```

## Step 2: Add to Main Window Class

### Option A: As Central Widget (Full Screen)

```python
from PyQt6.QtWidgets import QMainWindow, QStackedWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Create project manager
        self.project_manager = ProjectManager()

        # Create stacked widget for views
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        # Create projects page
        self.projects_page = ProjectsPage(self.project_manager)
        self.projects_page.project_selected.connect(self.on_project_selected)

        # Add to stack
        self.stacked_widget.addWidget(self.projects_page)  # Index 0

        # Start with projects page
        self.stacked_widget.setCurrentIndex(0)

    def on_project_selected(self, project: Project):
        """Handle project selection - switch to project view"""
        print(f"Opening project: {project.name}")
        # TODO: Switch to project processing view
        # self.open_project_view(project)
```

### Option B: As Part of Navigation System

```python
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Setup
        self.project_manager = ProjectManager()
        self.current_project = None

        # Create main layout with sidebar
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)

        # Sidebar navigation
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)

        # Content area (stacked widget)
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack, 1)

        # Add pages
        self.projects_page = ProjectsPage(self.project_manager)
        self.projects_page.project_selected.connect(self.on_project_selected)
        self.content_stack.addWidget(self.projects_page)  # Index 0

        # TODO: Add other pages (documents, processing, results)

        self.setCentralWidget(central_widget)

    def _create_sidebar(self):
        """Create sidebar with navigation buttons"""
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        layout = QVBoxLayout(sidebar)

        # Projects button
        projects_btn = QPushButton("项目管理")
        projects_btn.clicked.connect(lambda: self.show_projects_page())
        layout.addWidget(projects_btn)

        # Other navigation buttons...
        layout.addStretch()

        return sidebar

    def show_projects_page(self):
        """Show projects page"""
        self.content_stack.setCurrentWidget(self.projects_page)
        self.projects_page.refresh_projects()  # Refresh list

    def on_project_selected(self, project: Project):
        """Handle project selection"""
        self.current_project = project
        print(f"Selected project: {project.name}")
        # Switch to project view
        # self.show_project_view()
```

## Step 3: Handle Project Selection

When a project is selected, you typically want to:

1. Store the current project reference
2. Switch to the project processing view
3. Load project data (documents, matches, etc.)

```python
def on_project_selected(self, project: Project):
    """Handle project selection"""
    # Store current project
    self.current_project = project

    # Update window title
    self.setWindowTitle(f"引典 - {project.name}")

    # Load project data
    self.load_project_data(project)

    # Switch to project view
    self.show_project_view()

def load_project_data(self, project: Project):
    """Load project data into the application"""
    # Initialize managers for this project
    from models.document import DocumentManager
    self.doc_manager = DocumentManager(project.db_path)

    # Load documents
    self.source_docs = self.doc_manager.get_source_documents()
    self.target_docs = self.doc_manager.get_target_documents()

    # Load matches if available
    # self.load_matches(project)

def show_project_view(self):
    """Switch to project processing view"""
    # Show the main project interface
    # This would be your existing main_window_simple.py content
    pass
```

## Step 4: Add "Back to Projects" Button

In your project view, add a button to return to the projects list:

```python
def create_back_button(self):
    """Create back to projects button"""
    back_btn = QPushButton("← 返回项目列表")
    back_btn.clicked.connect(self.return_to_projects)
    return back_btn

def return_to_projects(self):
    """Return to projects page"""
    # Clear current project
    self.current_project = None

    # Update window title
    self.setWindowTitle("引典 - 项目管理")

    # Switch to projects page
    self.show_projects_page()
```

## Complete Example

Here's a minimal complete example:

```python
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt6.QtCore import Qt

from ui.pages.projects_page import ProjectsPage
from ui.styles.fonts import setup_application_fonts
from models.project import Project, ProjectManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("引典 - 项目管理")
        self.resize(1400, 900)

        # Initialize
        self.project_manager = ProjectManager()
        self.current_project = None

        # Create stacked widget
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Add projects page
        self.projects_page = ProjectsPage(self.project_manager)
        self.projects_page.project_selected.connect(self.on_project_selected)
        self.stack.addWidget(self.projects_page)

        # TODO: Add other views
        # self.project_view = ProjectView()
        # self.stack.addWidget(self.project_view)

    def on_project_selected(self, project: Project):
        """Handle project selection"""
        self.current_project = project
        self.setWindowTitle(f"引典 - {project.name}")
        print(f"Selected project: {project.name}")

        # Switch to project view
        # self.stack.setCurrentWidget(self.project_view)
        # self.project_view.load_project(project)

def main():
    app = QApplication(sys.argv)
    setup_application_fonts(app)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

## Signal Flow

```
User Action                 Signal                      Handler
───────────                ──────                      ───────
Click "+ 新建项目"    →    (internal)              →    _on_new_project()
                                                         └─> Creates project
                                                         └─> Refreshes list

Click project card    →    project_selected(Project) →  on_project_selected()
                                                         └─> Loads project
                                                         └─> Switches view

Click "删除"          →    delete_requested(Project) →  _on_delete_project()
                                                         └─> Shows confirmation
                                                         └─> Deletes project
                                                         └─> Refreshes list
```

## Best Practices

1. **Always refresh on return**: Call `refresh_projects()` when returning to the projects page to show latest changes.

2. **Handle project deletion**: If the current project is deleted, clear `self.current_project` and return to projects page.

3. **Persist last project**: Consider saving the last opened project and auto-opening it on app start:

```python
import json
import os

SETTINGS_FILE = os.path.expanduser("~/.yindian_settings.json")

def save_last_project(self, project: Project):
    """Save last opened project"""
    settings = {}
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'r') as f:
            settings = json.load(f)

    settings['last_project_dir'] = project.project_dir

    with open(SETTINGS_FILE, 'w') as f:
        json.dump(settings, f)

def load_last_project(self) -> Optional[Project]:
    """Load last opened project"""
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'r') as f:
            settings = json.load(f)
            project_dir = settings.get('last_project_dir')
            if project_dir and os.path.exists(project_dir):
                return self.project_manager.load_project(project_dir)
    return None
```

4. **Window state**: Preserve window size/position across sessions.

5. **Error handling**: Always wrap project operations in try-except blocks and show user-friendly error messages.

## Testing the Integration

1. Run your main window
2. Verify you can see the projects page
3. Create a new project
4. Click on the project card
5. Verify the `on_project_selected` handler is called
6. Check console output for debug messages

## Troubleshooting

### Projects page is blank
- Check that `ProjectManager().list_projects()` returns projects
- Verify projects directory exists: `~/引典项目/`
- Call `refresh_projects()` explicitly

### Project selection not working
- Verify signal connection: `projects_page.project_selected.connect(handler)`
- Check that handler method signature matches: `handler(project: Project)`
- Add print statements in handler to debug

### Styling issues
- Ensure fonts are loaded: `setup_application_fonts(app)`
- Check theme manager is initialized
- Verify parent widget background color doesn't interfere

## Next Steps

After integrating the Projects Page:

1. Create project view page (documents, processing controls)
2. Add results view page (match results display)
3. Implement navigation between views
4. Add "Back to Projects" button in other views
5. Persist UI state between sessions

## File Locations

- **Projects Page**: `/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/pages/projects_page.py`
- **Test Script**: `/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/test_projects_page.py`
- **Documentation**: `/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/ui/pages/README.md`
- **This Guide**: `/Users/lizhouyuan/PycharmProjects/深度學習/17 文本引文自动匹配/software/INTEGRATION_GUIDE.md`
