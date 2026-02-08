"""
Test script for Projects Page
Run this to see the Projects page in action
"""
import sys
from PyQt6.QtWidgets import QApplication

from ui.pages.projects_page import ProjectsPage
from ui.styles.fonts import setup_application_fonts
from models.project import ProjectManager


def main():
    app = QApplication(sys.argv)

    # Setup fonts
    setup_application_fonts(app)

    # Create projects page
    page = ProjectsPage()

    # Connect signals for testing
    page.project_selected.connect(
        lambda p: print(f"Project selected: {p.name} (ID: {p.id})")
    )
    page.project_deleted.connect(
        lambda pid: print(f"Project deleted: {pid}")
    )

    # Show window
    page.resize(1400, 900)
    page.setWindowTitle("Projects Page - Japanese-Swiss Design")
    page.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
