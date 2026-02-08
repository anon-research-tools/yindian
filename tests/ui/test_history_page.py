"""
测试历史记录页面
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from ui.pages.history_page import HistoryPage
from ui.styles.fonts import setup_application_fonts
from models.project import ProjectManager


class TestWindow(QMainWindow):
    """测试窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("历史记录页面测试")
        self.setGeometry(100, 100, 1200, 800)

        # Create project manager
        project_manager = ProjectManager()

        # Set central widget
        self.history_page = HistoryPage(project_manager)
        self.history_page.report_requested.connect(self._on_report_requested)
        self.setCentralWidget(self.history_page)

    def _on_report_requested(self, project):
        """Handle report view request"""
        print(f"View report for project: {project.name}")
        # In a real app, this would open the report in a browser or viewer


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Setup fonts
    setup_application_fonts(app)

    # Create and show window
    window = TestWindow()
    window.show()

    sys.exit(app.exec())
