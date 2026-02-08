"""
Test/Demo script for BannerMessage component
Showcases all banner variants and features
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton
from PyQt6.QtCore import Qt

from ui.components.banner_message import (
    BannerMessage,
    InfoBanner,
    SuccessBanner,
    WarningBanner,
    DangerBanner
)
from ui.styles.fonts import setup_application_fonts
from ui.styles.theme_manager import ThemeManager


class BannerDemoWindow(QMainWindow):
    """Demo window to showcase banner components"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Banner Message Component Demo")
        self.setMinimumSize(800, 600)

        # Apply theme
        self.theme = ThemeManager()

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        # Layout
        layout = QVBoxLayout(central)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # Title
        title_label = QPushButton("Banner Component Demo")
        title_label.setEnabled(False)
        title_label.setStyleSheet("""
            QPushButton {
                font-size: 24px;
                font-weight: 600;
                background: transparent;
                border: none;
                color: #000000;
            }
        """)
        layout.addWidget(title_label)

        # Default banner
        self.default_banner = BannerMessage(
            message="引典 - 专注于古籍文献智能分析 • Developed with ❤ by 引典团队"
        )
        self.default_banner.closed.connect(lambda: print("Default banner closed"))
        layout.addWidget(self.default_banner)

        # Info banner
        self.info_banner = InfoBanner(
            message="This is an informational message with blue accent"
        )
        self.info_banner.closed.connect(lambda: print("Info banner closed"))
        layout.addWidget(self.info_banner)

        # Success banner
        self.success_banner = SuccessBanner(
            message="Operation completed successfully! All files have been processed."
        )
        self.success_banner.closed.connect(lambda: print("Success banner closed"))
        layout.addWidget(self.success_banner)

        # Warning banner
        self.warning_banner = WarningBanner(
            message="Warning: Please check your configuration before proceeding"
        )
        self.warning_banner.closed.connect(lambda: print("Warning banner closed"))
        layout.addWidget(self.warning_banner)

        # Danger banner
        self.danger_banner = DangerBanner(
            message="Error: Failed to load resources. Please restart the application."
        )
        self.danger_banner.closed.connect(lambda: print("Danger banner closed"))
        layout.addWidget(self.danger_banner)

        # Control buttons
        layout.addStretch()

        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(10)

        # Show all button
        show_all_btn = QPushButton("Show All Banners")
        show_all_btn.clicked.connect(self.show_all_banners)
        show_all_btn.setObjectName("primaryButton")
        btn_layout.addWidget(show_all_btn)

        # Hide all button
        hide_all_btn = QPushButton("Hide All Banners")
        hide_all_btn.clicked.connect(self.hide_all_banners)
        btn_layout.addWidget(hide_all_btn)

        # Change message button
        change_msg_btn = QPushButton("Change Default Message")
        change_msg_btn.clicked.connect(self.change_default_message)
        btn_layout.addWidget(change_msg_btn)

        layout.addLayout(btn_layout)

        # Apply global stylesheet
        self.setStyleSheet(self.theme.get_stylesheet())

    def show_all_banners(self):
        """Show all banners with fade in animation"""
        self.default_banner.show()
        self.info_banner.show()
        self.success_banner.show()
        self.warning_banner.show()
        self.danger_banner.show()

    def hide_all_banners(self):
        """Hide all banners immediately"""
        self.default_banner.hide()
        self.info_banner.hide()
        self.success_banner.hide()
        self.warning_banner.hide()
        self.danger_banner.hide()

    def change_default_message(self):
        """Change the default banner message"""
        self.default_banner.set_message(
            "Message updated dynamically! 🎉 New features are now available."
        )


def main():
    """Run the banner demo"""
    app = QApplication(sys.argv)

    # Setup fonts
    setup_application_fonts(app)

    # Create and show window
    window = BannerDemoWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
