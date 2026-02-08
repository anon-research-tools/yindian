"""
Theme system for 引典 - QSS stylesheet generator.

Generates Qt stylesheets based on design tokens.
"""
from .tokens import Tokens


class Theme:
    """
    QSS stylesheet generator.

    Usage:
        from ui.design.theme import Theme

        # Get complete stylesheet
        app.setStyleSheet(Theme.get_stylesheet())

        # Get specific component styles
        button_style = Theme.button_primary()
    """

    _tokens = Tokens

    @classmethod
    def get_stylesheet(cls) -> str:
        """Generate the complete application stylesheet."""
        c = cls._tokens.colors
        s = cls._tokens.spacing
        r = cls._tokens.radius
        f = cls._tokens.fonts

        return f"""
            /* ===== Global Reset ===== */
            * {{
                font-family: {f.FAMILY_PRIMARY};
                outline: none;
            }}

            QMainWindow {{
                background-color: {c.BG_WINDOW};
            }}

            QWidget {{
                background-color: transparent;
            }}

            /* ===== Scroll Areas ===== */
            QScrollArea {{
                background: transparent;
                border: none;
            }}

            QScrollBar:vertical {{
                background: transparent;
                width: 8px;
                margin: 4px 2px 4px 0;
            }}

            QScrollBar::handle:vertical {{
                background: rgba(0, 0, 0, 0.15);
                border-radius: 4px;
                min-height: 30px;
            }}

            QScrollBar::handle:vertical:hover {{
                background: rgba(0, 0, 0, 0.25);
            }}

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {{
                height: 0;
            }}

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background: transparent;
            }}

            /* ===== Labels ===== */
            QLabel {{
                color: {c.TEXT_PRIMARY};
                background: transparent;
            }}

            QLabel#secondary {{
                color: {c.TEXT_SECONDARY};
            }}

            QLabel#tertiary {{
                color: {c.TEXT_TERTIARY};
            }}

            /* ===== Buttons ===== */
            QPushButton {{
                background-color: {c.ACCENT};
                color: {c.TEXT_ON_ACCENT};
                border: none;
                border-radius: {r.BASE}px;
                padding: 10px 24px;
                font-size: {f.SIZE_BASE}px;
                font-weight: {f.WEIGHT_MEDIUM};
            }}

            QPushButton:hover {{
                background-color: {c.ACCENT_HOVER};
            }}

            QPushButton:pressed {{
                background-color: #A84838;
            }}

            QPushButton:disabled {{
                background-color: {c.TEXT_QUATERNARY};
            }}

            QPushButton#secondary {{
                background-color: transparent;
                color: {c.TEXT_SECONDARY};
                border: 1px solid {c.BORDER};
            }}

            QPushButton#secondary:hover {{
                background-color: rgba(0, 0, 0, 0.03);
                border-color: {c.BORDER_HOVER};
            }}

            /* ===== Input Fields ===== */
            QLineEdit {{
                background-color: {c.BG_CARD_SOLID};
                border: 1px solid {c.BORDER};
                border-radius: {r.MD}px;
                padding: 10px 14px;
                font-size: {f.SIZE_BASE}px;
                color: {c.TEXT_PRIMARY};
                selection-background-color: {c.ACCENT};
            }}

            QLineEdit:focus {{
                border-color: {c.ACCENT};
            }}

            QLineEdit::placeholder {{
                color: {c.TEXT_QUATERNARY};
            }}

            /* ===== Combo Box ===== */
            QComboBox {{
                background-color: {c.BG_CARD_SOLID};
                border: 1px solid {c.BORDER};
                border-radius: {r.MD}px;
                padding: 8px 12px;
                font-size: {f.SIZE_BASE}px;
                color: {c.TEXT_PRIMARY};
            }}

            QComboBox:hover {{
                border-color: {c.BORDER_HOVER};
            }}

            QComboBox:focus {{
                border-color: {c.ACCENT};
            }}

            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}

            QComboBox::down-arrow {{
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid {c.TEXT_TERTIARY};
            }}

            /* ===== Spin Box ===== */
            QSpinBox, QDoubleSpinBox {{
                background-color: {c.BG_CARD_SOLID};
                border: 1px solid {c.BORDER};
                border-radius: {r.MD}px;
                padding: 8px 12px;
                font-size: {f.SIZE_BASE}px;
                color: {c.TEXT_PRIMARY};
            }}

            QSpinBox:focus, QDoubleSpinBox:focus {{
                border-color: {c.ACCENT};
            }}

            /* ===== Checkbox ===== */
            QCheckBox {{
                color: {c.TEXT_PRIMARY};
                spacing: 8px;
                font-size: {f.SIZE_BASE}px;
            }}

            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 1.5px solid {c.BORDER_HOVER};
                border-radius: 4px;
                background: {c.BG_CARD_SOLID};
            }}

            QCheckBox::indicator:hover {{
                border-color: {c.ACCENT};
            }}

            QCheckBox::indicator:checked {{
                background: {c.ACCENT};
                border-color: {c.ACCENT};
            }}

            /* ===== Radio Button ===== */
            QRadioButton {{
                color: {c.TEXT_PRIMARY};
                spacing: 8px;
                font-size: {f.SIZE_BASE}px;
            }}

            QRadioButton::indicator {{
                width: 18px;
                height: 18px;
                border: 1.5px solid {c.BORDER_HOVER};
                border-radius: 9px;
                background: {c.BG_CARD_SOLID};
            }}

            QRadioButton::indicator:hover {{
                border-color: {c.ACCENT};
            }}

            QRadioButton::indicator:checked {{
                background: {c.ACCENT};
                border-color: {c.ACCENT};
            }}

            /* ===== Progress Bar ===== */
            QProgressBar {{
                background-color: rgba(0, 0, 0, 0.05);
                border: none;
                border-radius: 2px;
                height: 4px;
                text-align: center;
            }}

            QProgressBar::chunk {{
                background-color: {c.ACCENT};
                border-radius: 2px;
            }}

            /* ===== Group Box ===== */
            QGroupBox {{
                background-color: {c.BG_CARD_SOLID};
                border: 1px solid {c.BORDER};
                border-radius: {r.LG}px;
                margin-top: 12px;
                padding: 20px;
                font-weight: {f.WEIGHT_MEDIUM};
            }}

            QGroupBox::title {{
                color: {c.TEXT_PRIMARY};
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
                margin-left: 8px;
            }}

            /* ===== Tab Widget ===== */
            QTabWidget::pane {{
                background-color: {c.BG_CARD_SOLID};
                border: 1px solid {c.BORDER};
                border-radius: {r.LG}px;
                margin-top: -1px;
            }}

            QTabBar::tab {{
                background-color: transparent;
                color: {c.TEXT_SECONDARY};
                padding: 10px 20px;
                margin-right: 4px;
                border-bottom: 2px solid transparent;
            }}

            QTabBar::tab:selected {{
                color: {c.ACCENT};
                border-bottom-color: {c.ACCENT};
            }}

            QTabBar::tab:hover:!selected {{
                color: {c.TEXT_PRIMARY};
            }}

            /* ===== Dialog ===== */
            QDialog {{
                background-color: {c.BG_CARD_SOLID};
            }}

            /* ===== Message Box ===== */
            QMessageBox {{
                background-color: {c.BG_CARD_SOLID};
            }}

            QMessageBox QLabel {{
                color: {c.TEXT_PRIMARY};
                font-size: {f.SIZE_BASE}px;
            }}

            /* ===== Tooltip ===== */
            QToolTip {{
                background-color: {c.BG_NAV};
                color: {c.TEXT_ON_DARK};
                border: none;
                border-radius: {r.SM}px;
                padding: 6px 10px;
                font-size: {f.SIZE_SM}px;
            }}

            /* ===== Slider ===== */
            QSlider::groove:horizontal {{
                height: 4px;
                background: rgba(0, 0, 0, 0.08);
                border-radius: 2px;
            }}

            QSlider::handle:horizontal {{
                width: 16px;
                height: 16px;
                margin: -6px 0;
                background: {c.BG_CARD_SOLID};
                border: 2px solid {c.ACCENT};
                border-radius: 8px;
            }}

            QSlider::handle:horizontal:hover {{
                background: {c.ACCENT_LIGHT};
            }}

            QSlider::sub-page:horizontal {{
                background: {c.ACCENT};
                border-radius: 2px;
            }}
        """

    @classmethod
    def card_style(cls) -> str:
        """Style for card containers with frosted glass effect."""
        c = cls._tokens.colors
        r = cls._tokens.radius
        return f"""
            background-color: {c.BG_CARD};
            border: 0.5px solid {c.BORDER};
            border-radius: {r.XL}px;
        """

    @classmethod
    def nav_rail_style(cls) -> str:
        """Style for the navigation rail."""
        c = cls._tokens.colors
        s = cls._tokens.spacing
        return f"""
            background-color: {c.BG_NAV};
            min-width: {s.NAV_WIDTH}px;
            max-width: {s.NAV_WIDTH}px;
        """

    @classmethod
    def nav_button_style(cls, active: bool = False) -> str:
        """Style for navigation buttons."""
        c = cls._tokens.colors
        r = cls._tokens.radius

        if active:
            return f"""
                background-color: rgba(255, 255, 255, 0.12);
                border: none;
                border-radius: {r.MD}px;
                padding: 10px;
            """
        else:
            return f"""
                background-color: transparent;
                border: none;
                border-radius: {r.MD}px;
                padding: 10px;
            """

    @classmethod
    def drop_zone_style(cls, state: str = "default") -> str:
        """
        Style for drop zone in upload cards.

        Args:
            state: "default", "hover", "active", or "has_files"
        """
        c = cls._tokens.colors
        r = cls._tokens.radius

        if state == "active":
            return f"""
                background-color: {c.ACCENT_LIGHT};
                border: 1.5px dashed {c.ACCENT};
                border-radius: {r.BASE}px;
            """
        elif state == "has_files":
            return f"""
                background-color: {c.SUCCESS_LIGHT};
                border: 1.5px solid {c.SUCCESS};
                border-radius: {r.BASE}px;
            """
        elif state == "hover":
            return f"""
                background-color: rgba(0, 0, 0, 0.02);
                border: 1.5px dashed {c.BORDER_HOVER};
                border-radius: {r.BASE}px;
            """
        else:
            return f"""
                background-color: {c.BG_SECONDARY};
                border: 1.5px dashed {c.BORDER};
                border-radius: {r.BASE}px;
            """
