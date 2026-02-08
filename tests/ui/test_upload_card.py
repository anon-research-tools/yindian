#!/usr/bin/env python3
"""
Test/Demo for UploadCard Component
Shows the Japanese-Swiss design system implementation
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QHBoxLayout, QWidget
from PyQt6.QtCore import Qt

from ui.components.upload_card import UploadCard
from ui.styles.fonts import setup_application_fonts


class UploadCardDemo(QMainWindow):
    """Demo window showing both source and target upload cards"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("UploadCard Component Demo - Japanese-Swiss Design")
        self.setGeometry(100, 100, 1200, 700)

        # Setup fonts
        setup_application_fonts()

        # Create central widget
        central = QWidget()
        self.setCentralWidget(central)

        # Layout with two cards side by side
        layout = QHBoxLayout(central)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)

        # Source card (red accent)
        self.source_card = UploadCard(
            card_type="source",
            title_en="SOURCE DOCUMENTS",
            title_cn="原典文献",
            subtitle="Original Ancient Texts • 原书",
            accent_color="#DC2626",
            footer_text="Powered by 引典团队",
            footer_icon="✨"
        )
        self.source_card.files_added.connect(self.on_source_files_added)
        self.source_card.file_count_changed.connect(
            lambda count: print(f"Source files: {count}")
        )
        layout.addWidget(self.source_card)

        # Target card (blue accent)
        self.target_card = UploadCard(
            card_type="target",
            title_en="REFERENCE LIBRARY",
            title_cn="古籍典藏",
            subtitle="Classical Text Collection • 文库",
            accent_color="#3B82F6",
            footer_text="Version 2.0 • 2024",
            footer_icon="📚"
        )
        self.target_card.files_added.connect(self.on_target_files_added)
        self.target_card.file_count_changed.connect(
            lambda count: print(f"Target files: {count}")
        )
        layout.addWidget(self.target_card)

        # Apply background
        self.setStyleSheet("QMainWindow { background-color: #FAFAFA; }")

    def on_source_files_added(self, files: list):
        """Handle source files added"""
        print(f"\n[Source] Files added: {len(files)}")
        for f in files:
            print(f"  - {f}")

    def on_target_files_added(self, files: list):
        """Handle target files added"""
        print(f"\n[Target] Files added: {len(files)}")
        for f in files:
            print(f"  - {f}")


def main():
    app = QApplication(sys.argv)

    # Set app-level font
    setup_application_fonts(app)

    # Create and show demo
    demo = UploadCardDemo()
    demo.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
