# History Page Integration Guide

This guide shows how to integrate the History Page into your main application.

## Quick Start

### 1. Import the History Page

```python
from ui.pages import HistoryPage
from models.project import ProjectManager
```

### 2. Create Instance

```python
# In your main window __init__
self.project_manager = ProjectManager()
self.history_page = HistoryPage(self.project_manager)
```

### 3. Connect Signals

```python
# Handle report viewing
self.history_page.report_requested.connect(self._open_report)
```

### 4. Add to Layout

```python
# Option A: As central widget
self.setCentralWidget(self.history_page)

# Option B: In stacked widget
self.stacked_widget.addWidget(self.history_page)

# Option C: In tab widget
self.tab_widget.addTab(self.history_page, "历史")
```

## Complete Integration Example

### Main Window with Navigation

```python
from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QStackedWidget
from ui.pages import HistoryPage
from models.project import ProjectManager
import os
from PyQt6.QtGui import QDesktopServices, QUrl

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("引典 - 文本引文自动匹配")
        self.setGeometry(100, 100, 1400, 900)

        # Initialize project manager
        self.project_manager = ProjectManager()

        self._init_ui()

    def _init_ui(self):
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar navigation
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)

        # Content area with stacked pages
        self.stacked_widget = QStackedWidget()

        # Add pages
        self.home_page = self._create_home_page()  # Your existing home page
        self.history_page = HistoryPage(self.project_manager)
        self.settings_page = self._create_settings_page()  # Your settings page

        self.stacked_widget.addWidget(self.home_page)      # Index 0
        self.stacked_widget.addWidget(self.history_page)   # Index 1
        self.stacked_widget.addWidget(self.settings_page)  # Index 2

        # Connect signals
        self.history_page.report_requested.connect(self._open_report)

        main_layout.addWidget(self.stacked_widget, 1)

    def _create_sidebar(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QFrame

        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #000000;
                border-right: 1px solid #E5E5E5;
            }
        """)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 24, 16, 24)
        layout.setSpacing(8)

        # Navigation buttons
        self.nav_home = self._create_nav_button("首页", 0)
        self.nav_history = self._create_nav_button("历史", 1)
        self.nav_settings = self._create_nav_button("设置", 2)

        layout.addWidget(self.nav_home)
        layout.addWidget(self.nav_history)
        layout.addWidget(self.nav_settings)
        layout.addStretch()

        return sidebar

    def _create_nav_button(self, text: str, page_index: int) -> QPushButton:
        from PyQt6.QtCore import Qt

        btn = QPushButton(text)
        btn.setFixedHeight(40)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #FAFAFA;
                border: none;
                text-align: left;
                padding-left: 16px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #333333;
            }
        """)
        btn.clicked.connect(lambda: self._switch_page(page_index))
        return btn

    def _switch_page(self, index: int):
        self.stacked_widget.setCurrentIndex(index)

        # Refresh history when switching to it
        if index == 1:
            self.history_page.refresh_history()

    def _open_report(self, project):
        """Open report in browser"""
        output_dir = project.output_dir
        if not os.path.exists(output_dir):
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "错误", "报告文件不存在")
            return

        # Find HTML report
        html_files = [f for f in os.listdir(output_dir) if f.endswith('.html')]
        if not html_files:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "错误", "未找到报告文件")
            return

        # Open in browser
        report_path = os.path.join(output_dir, html_files[0])
        url = QUrl.fromLocalFile(report_path)
        QDesktopServices.openUrl(url)
```

## Menu Bar Integration

Add menu item to navigate to history:

```python
def _create_menu_bar(self):
    menubar = self.menuBar()

    # View menu
    view_menu = menubar.addMenu("视图")

    history_action = view_menu.addAction("历史记录")
    history_action.setShortcut("Ctrl+H")
    history_action.triggered.connect(lambda: self._switch_page(1))
```

## Keyboard Shortcuts

```python
from PyQt6.QtGui import QAction, QKeySequence

def _setup_shortcuts(self):
    # Navigate to history with Ctrl+H
    history_shortcut = QAction(self)
    history_shortcut.setShortcut(QKeySequence("Ctrl+H"))
    history_shortcut.triggered.connect(lambda: self._switch_page(1))
    self.addAction(history_shortcut)

    # Refresh history with F5 (when on history page)
    refresh_shortcut = QAction(self)
    refresh_shortcut.setShortcut(QKeySequence("F5"))
    refresh_shortcut.triggered.connect(self._refresh_current_page)
    self.addAction(refresh_shortcut)

def _refresh_current_page(self):
    if self.stacked_widget.currentWidget() == self.history_page:
        self.history_page.refresh_history()
```

## Context Menu for History Cards

If you want to add right-click menus:

```python
# In HistoryCard class
def mousePressEvent(self, event):
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QMenu

    if event.button() == Qt.MouseButton.RightButton:
        menu = QMenu(self)

        view_action = menu.addAction("查看报告")
        view_action.triggered.connect(lambda: self.report_requested.emit(self.project))

        delete_action = menu.addAction("删除项目")
        delete_action.triggered.connect(self._delete_project)

        menu.exec(event.globalPosition().toPoint())
    else:
        super().mousePressEvent(event)

def _delete_project(self):
    from PyQt6.QtWidgets import QMessageBox

    reply = QMessageBox.question(
        self,
        "确认删除",
        f"确定要删除项目「{self.project.name}」吗？\n\n此操作不可恢复。",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )

    if reply == QMessageBox.StandardButton.Yes:
        # Emit signal for parent to handle
        self.delete_requested.emit(self.project)
```

## Auto-Refresh on Project Completion

Update history automatically when processing completes:

```python
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # ... existing code ...

        # Connect to processing completion
        self.processing_thread.finished.connect(self._on_processing_finished)

    def _on_processing_finished(self, success, message, match_count):
        # Show completion message
        from PyQt6.QtWidgets import QMessageBox
        if success:
            QMessageBox.information(self, "完成", f"处理完成！\n找到 {match_count} 个匹配。")

            # Auto-refresh history
            self.history_page.refresh_history()

            # Optional: auto-switch to history page
            self._switch_page(1)
        else:
            QMessageBox.warning(self, "错误", f"处理失败：{message}")
```

## Status Bar Integration

Show history stats in status bar:

```python
def _update_status_bar(self):
    projects = self.project_manager.list_projects()

    completed = len([p for p in projects if p.status == ProjectStatus.COMPLETED])
    total = len(projects)
    total_matches = sum(p.total_matches for p in projects)

    self.statusBar().showMessage(
        f"总项目: {total} | 已完成: {completed} | 总匹配: {total_matches}"
    )
```

## Theme Integration

If your app supports theme switching:

```python
from ui.styles.theme_manager import ThemeManager, Theme

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.theme_manager = ThemeManager()

        # ... create pages ...

    def toggle_theme(self):
        self.theme_manager.toggle_theme()

        # Pages will automatically update via stylesheet
        # But you may need to refresh if using inline styles
        self.history_page.refresh_history()
```

## Export Functionality

Add export button to history page:

```python
# In MainWindow
def _setup_history_export(self):
    # Add export button to history page toolbar
    export_btn = QPushButton("导出历史")
    export_btn.clicked.connect(self._export_history)

    # Insert into history page layout
    # (This requires modifying HistoryPage to expose its header layout)

def _export_history(self):
    from PyQt6.QtWidgets import QFileDialog
    import json

    filepath, _ = QFileDialog.getSaveFileName(
        self,
        "导出历史",
        "",
        "JSON文件 (*.json);;CSV文件 (*.csv)"
    )

    if filepath:
        projects = self.project_manager.list_projects()
        data = [p.to_dict() for p in projects]

        if filepath.endswith('.json'):
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        elif filepath.endswith('.csv'):
            import csv
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
```

## Notification Integration

Show notifications when navigating to history:

```python
from PyQt6.QtWidgets import QSystemTrayIcon
from PyQt6.QtGui import QIcon

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Setup system tray
        self.tray_icon = QSystemTrayIcon(QIcon("icon.png"), self)
        self.tray_icon.show()

    def _show_history_notification(self):
        completed_count = len([
            p for p in self.project_manager.list_projects()
            if p.status == ProjectStatus.COMPLETED
        ])

        self.tray_icon.showMessage(
            "历史记录",
            f"您有 {completed_count} 个已完成的项目",
            QSystemTrayIcon.MessageIcon.Information,
            3000  # 3 seconds
        )
```

## Analytics Integration

Track history page usage:

```python
def _switch_page(self, index: int):
    super()._switch_page(index)

    # Log page view
    if index == 1:  # History page
        from core.logging_config import get_logger
        logger = get_logger("analytics")
        logger.info("User viewed history page")

        # If using analytics service
        # analytics.track('page_view', {'page': 'history'})
```

## Testing the Integration

### Manual Test Checklist

- [ ] History page loads without errors
- [ ] Projects display correctly
- [ ] Status badges show correct colors
- [ ] Date formatting is correct
- [ ] View report button opens reports
- [ ] Refresh button reloads data
- [ ] Filter buttons render (even if not functional yet)
- [ ] Empty state shows when no projects
- [ ] Keyboard shortcuts work
- [ ] Theme switching updates colors
- [ ] Auto-refresh after processing works

### Unit Test Example

```python
import pytest
from PyQt6.QtWidgets import QApplication
from ui.pages import HistoryPage
from models.project import ProjectManager, Project, ProjectStatus

@pytest.fixture
def app():
    return QApplication([])

@pytest.fixture
def history_page(app):
    pm = ProjectManager()
    return HistoryPage(pm)

def test_history_page_creation(history_page):
    assert history_page is not None
    assert history_page.project_manager is not None

def test_empty_state(history_page):
    history_page.refresh_history()
    # Check that empty state is visible
    # (requires access to internal widgets)

def test_report_signal(history_page, qtbot):
    # Create mock project
    project = Project(name="Test", status=ProjectStatus.COMPLETED)

    with qtbot.waitSignal(history_page.report_requested, timeout=1000):
        history_page.report_requested.emit(project)
```

## Troubleshooting

### History page is blank
- Check that `ProjectManager` is initialized correctly
- Verify that projects exist in the database
- Call `refresh_history()` manually

### Reports don't open
- Verify that `output_dir` exists
- Check that HTML files are present
- Ensure `QDesktopServices.openUrl()` is working

### Styling looks wrong
- Verify that `ThemeManager` is initialized
- Check that fonts are loaded correctly
- Ensure stylesheet is applied

### Performance issues
- Consider pagination for 100+ projects
- Use lazy loading for large lists
- Profile with `cProfile` if needed

## Summary

The History Page is designed to integrate seamlessly with your application. Key integration points:

1. **Initialization**: Pass `ProjectManager` to constructor
2. **Signals**: Connect `report_requested` signal
3. **Layout**: Add to stacked widget or tab widget
4. **Refresh**: Call `refresh_history()` when needed
5. **Theme**: Automatically uses `ThemeManager`

For questions or issues, refer to:
- `HISTORY_PAGE_README.md` - Usage guide
- `COMPONENT_SPECS.md` - Design specs
- `VISUAL_REFERENCE.md` - Visual layouts
- `HISTORY_PAGE_SUMMARY.md` - Feature overview
