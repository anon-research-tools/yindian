#!/usr/bin/env python3
"""
Animation Test Script
Tests all hover animations for the Japanese-Swiss design system
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel
from PyQt6.QtCore import Qt

# Import components with animations
from ui.components.navigation_rail import NavigationRail
from ui.components.upload_card import UploadCard
from ui.components.banner_message import BannerMessage, InfoBanner, SuccessBanner
from ui.pages.projects_page import ProjectCard
from ui.pages.history_page import HistoryCard
from models.project import Project, ProjectStatus


class AnimationTestWindow(QMainWindow):
    """Test window to demonstrate all animations"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Animation Test - Japanese-Swiss Design")
        self.setGeometry(100, 100, 1200, 800)

        # Main widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(32)
        layout.setContentsMargins(48, 48, 48, 48)

        # Set background
        self.setStyleSheet("background-color: #F5F5F5;")

        # Title
        title = QLabel("Hover Animation Test")
        title.setStyleSheet("font-size: 32px; font-weight: 600; color: #000000;")
        layout.addWidget(title)

        # Instructions
        instructions = QLabel(
            "Hover over each component to see smooth animations:\n"
            "• NavigationRail buttons: Color + Scale (200ms)\n"
            "• UploadCard: Border + Shadow (300ms)\n"
            "• ProjectCard: Border + Background (200ms)\n"
            "• HistoryCard: Border + Background + Shadow (200ms)\n"
            "• BannerMessage: Fade In/Out (200ms)"
        )
        instructions.setStyleSheet("font-size: 14px; color: #666666; line-height: 1.6;")
        layout.addWidget(instructions)

        # Test Banner Message
        banner = BannerMessage(
            message="Test Banner - Click X to see fade out animation",
            parent=self
        )
        layout.addWidget(banner)

        # Test UploadCard
        card_label = QLabel("UploadCard:")
        card_label.setStyleSheet("font-size: 16px; font-weight: 600; color: #000000;")
        layout.addWidget(card_label)

        upload_card = UploadCard(
            card_type="source",
            title_en="SOURCE DOCUMENTS",
            title_cn="原典文献",
            subtitle="Hover to see border and shadow animation",
            accent_color="#DC2626",
            parent=self
        )
        upload_card.setMaximumHeight(350)
        layout.addWidget(upload_card)

        # Test ProjectCard
        project_label = QLabel("ProjectCard:")
        project_label.setStyleSheet("font-size: 16px; font-weight: 600; color: #000000;")
        layout.addWidget(project_label)

        test_project = Project(
            project_id="test_001",
            name="测试项目 - Hover Me",
            project_dir="/tmp/test",
            created_at="2026-02-05T12:00:00",
            updated_at="2026-02-05T12:00:00",
            status=ProjectStatus.NEW,
            total_matches=42,
            high_confidence_count=20,
            medium_confidence_count=15,
            low_confidence_count=7
        )
        project_card = ProjectCard(test_project, parent=self)
        layout.addWidget(project_card)

        # Test HistoryCard
        history_label = QLabel("HistoryCard:")
        history_label.setStyleSheet("font-size: 16px; font-weight: 600; color: #000000;")
        layout.addWidget(history_label)

        completed_project = Project(
            project_id="test_002",
            name="完成的项目 - Hover for Elevation",
            project_dir="/tmp/test2",
            created_at="2026-02-05T12:00:00",
            updated_at="2026-02-05T13:00:00",
            status=ProjectStatus.COMPLETED,
            total_matches=156,
            high_confidence_count=89,
            medium_confidence_count=45,
            low_confidence_count=22
        )
        history_card = HistoryCard(completed_project, parent=self)
        layout.addWidget(history_card)

        # Note about NavigationRail
        nav_note = QLabel(
            "Note: NavigationRail animations can be tested in the main application window "
            "on the left sidebar."
        )
        nav_note.setStyleSheet("font-size: 12px; color: #999999; font-style: italic;")
        layout.addWidget(nav_note)

        layout.addStretch()


def main():
    """Run the animation test"""
    app = QApplication(sys.argv)

    # Set application style
    app.setStyle('Fusion')

    window = AnimationTestWindow()
    window.show()

    print("\n" + "="*60)
    print("Animation Test Window Launched")
    print("="*60)
    print("\nInstructions:")
    print("1. Hover over each component to see animations")
    print("2. Watch for:")
    print("   - Smooth color transitions (200-300ms)")
    print("   - Border color changes")
    print("   - Shadow effects (elevation)")
    print("   - Background color transitions")
    print("3. Check that animations:")
    print("   - Start smoothly on hover")
    print("   - Reverse smoothly on leave")
    print("   - Don't lag or stutter")
    print("   - Feel natural and subtle")
    print("\n" + "="*60 + "\n")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
