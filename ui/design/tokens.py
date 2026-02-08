"""
Design tokens for 引典 - All design constants.

Based on macOS native design with frosted glass effects.
Uses 4px grid system for spacing.
"""
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ColorTokens:
    """Color palette - macOS native style."""

    # Backgrounds
    BG_WINDOW = "#F5F5F7"           # Window background (light gray)
    BG_CARD = "rgba(255,255,255,0.78)"  # Card with frosted glass
    BG_CARD_SOLID = "#FFFFFF"       # Solid card background
    BG_NAV = "#1C1C1E"              # Dark navigation rail
    BG_SECONDARY = "#F5F5F7"        # Secondary background
    BG_TERTIARY = "rgba(0,0,0,0.02)"  # Subtle background

    # Text
    TEXT_PRIMARY = "#1D1D1F"        # Primary text
    TEXT_SECONDARY = "#6E6E73"      # Secondary text
    TEXT_TERTIARY = "#86868B"       # Tertiary/hint text
    TEXT_QUATERNARY = "#AEAEB2"     # Very light text
    TEXT_ON_DARK = "#FFFFFF"        # Text on dark backgrounds
    TEXT_ON_ACCENT = "#FFFFFF"      # Text on accent color

    # Accent colors
    ACCENT = "#C45C48"              # Primary accent (warm red)
    ACCENT_LIGHT = "rgba(196,92,72,0.08)"  # Light accent bg
    ACCENT_HOVER = "#B85040"        # Accent hover state

    # Semantic colors
    SUCCESS = "#30B550"             # Success green
    SUCCESS_LIGHT = "rgba(48,181,80,0.08)"
    WARNING = "#FF9F0A"             # Warning orange
    ERROR = "#FF453A"               # Error red
    INFO = "#007AFF"                # Info blue
    INFO_LIGHT = "rgba(0,122,255,0.08)"

    # Borders
    BORDER = "rgba(0,0,0,0.06)"     # Default border
    BORDER_HOVER = "rgba(0,0,0,0.12)"  # Hover border
    BORDER_ACCENT = "rgba(196,92,72,0.3)"  # Accent tint border

    # Shadows (for CSS)
    SHADOW_SM = "0 1px 2px rgba(0,0,0,0.04)"
    SHADOW_MD = "0 4px 12px rgba(0,0,0,0.08)"
    SHADOW_LG = "0 8px 24px rgba(0,0,0,0.12)"

    @classmethod
    def as_dict(cls) -> Dict[str, str]:
        """Return all colors as a dictionary."""
        return {
            'bg-window': cls.BG_WINDOW,
            'bg-card': cls.BG_CARD,
            'bg-card-solid': cls.BG_CARD_SOLID,
            'bg-nav': cls.BG_NAV,
            'bg-secondary': cls.BG_SECONDARY,
            'bg-tertiary': cls.BG_TERTIARY,
            'text-primary': cls.TEXT_PRIMARY,
            'text-secondary': cls.TEXT_SECONDARY,
            'text-tertiary': cls.TEXT_TERTIARY,
            'text-quaternary': cls.TEXT_QUATERNARY,
            'text-on-dark': cls.TEXT_ON_DARK,
            'text-on-accent': cls.TEXT_ON_ACCENT,
            'accent': cls.ACCENT,
            'accent-light': cls.ACCENT_LIGHT,
            'accent-hover': cls.ACCENT_HOVER,
            'success': cls.SUCCESS,
            'success-light': cls.SUCCESS_LIGHT,
            'warning': cls.WARNING,
            'error': cls.ERROR,
            'info': cls.INFO,
            'info-light': cls.INFO_LIGHT,
            'border': cls.BORDER,
            'border-hover': cls.BORDER_HOVER,
            'border-accent': cls.BORDER_ACCENT,
        }


@dataclass(frozen=True)
class SpacingTokens:
    """Spacing values - 4px grid system."""

    XS = 4      # Extra small
    SM = 8      # Small
    MD = 12     # Medium
    BASE = 16   # Base unit
    LG = 24     # Large
    XL = 32     # Extra large
    XXL = 48    # 2x extra large

    # Specific layout values
    NAV_WIDTH = 72           # Navigation rail width
    CARD_WIDTH = 380         # Upload card width
    CARD_GAP = 32            # Gap between cards
    CONTENT_PADDING = 48     # Content area padding
    HEADER_TOP_PADDING = 48  # Header top spacing
    CARD_PADDING = 28        # Card internal padding

    # Window constraints
    WINDOW_MIN_WIDTH = 1024
    WINDOW_MIN_HEIGHT = 768
    WINDOW_DEFAULT_WIDTH = 1280
    WINDOW_DEFAULT_HEIGHT = 800
    WINDOW_MAX_WIDTH = 1440
    WINDOW_MAX_HEIGHT = 900


@dataclass(frozen=True)
class RadiusTokens:
    """Border radius values."""

    NONE = 0
    SM = 6      # Small elements
    MD = 8      # Input fields
    BASE = 12   # Buttons
    LG = 16     # Small cards
    XL = 20     # Large cards
    FULL = 9999  # Circular


@dataclass(frozen=True)
class FontTokens:
    """Typography tokens."""

    # Font families
    FAMILY_PRIMARY = "SF Pro Text, PingFang SC, -apple-system, system-ui, sans-serif"
    FAMILY_DISPLAY = "SF Pro Display, PingFang SC, -apple-system, sans-serif"
    FAMILY_MONO = "SF Mono, Menlo, monospace"

    # Font sizes
    SIZE_XS = 11
    SIZE_SM = 13
    SIZE_BASE = 16
    SIZE_LG = 20
    SIZE_XL = 24
    SIZE_2XL = 28
    SIZE_3XL = 34

    # Font weights (QFont.Weight values)
    WEIGHT_NORMAL = 400
    WEIGHT_MEDIUM = 500
    WEIGHT_SEMIBOLD = 600
    WEIGHT_BOLD = 700

    # Line heights (relative)
    LINE_HEIGHT_TIGHT = 1.2
    LINE_HEIGHT_NORMAL = 1.4
    LINE_HEIGHT_RELAXED = 1.6

    # Letter spacing (pixels)
    TRACKING_TIGHT = -0.5
    TRACKING_NORMAL = 0
    TRACKING_WIDE = 0.5


@dataclass(frozen=True)
class AnimationTokens:
    """Animation timing values."""

    DURATION_FAST = 100      # ms
    DURATION_NORMAL = 150    # ms
    DURATION_SLOW = 250      # ms

    # Easing (for QEasingCurve)
    EASE_OUT = "OutCubic"
    EASE_IN_OUT = "InOutCubic"


class Tokens:
    """
    Central access point for all design tokens.

    Usage:
        from ui.design.tokens import Tokens

        color = Tokens.colors.ACCENT
        spacing = Tokens.spacing.BASE
    """

    colors = ColorTokens
    spacing = SpacingTokens
    radius = RadiusTokens
    fonts = FontTokens
    animation = AnimationTokens

    @classmethod
    def color_dict(cls) -> Dict[str, str]:
        """Get colors as dictionary for template substitution."""
        return cls.colors.as_dict()
