"""
Theme Manager
Manages application themes and provides CSS styling
"""
import os
import json
from enum import Enum
from typing import Optional
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont, QFontDatabase

from core.logging_config import get_logger

logger = get_logger("theme_manager")

SETTINGS_FILE = os.path.expanduser("~/.yindian_settings.json")


class Theme(Enum):
    LIGHT = "light"
    DARK = "dark"


class ThemeManager:
    """Manages application themes and styling"""

    # Apple-Minimal Design System Colors
    LIGHT_COLORS = {
        # === 背景顏色系統 ===
        'bg-main': '#F2F2F7',            # 主背景
        'bg-card': 'rgba(255, 255, 255, 0.72)',  # 卡片背景 - 毛玻璃
        'bg-sidebar': 'rgba(30, 30, 30, 0.85)',  # 側邊欄
        'bg-drop-area': 'rgba(250, 250, 250, 0.5)',  # 拖放區域
        'bg-primary': '#FFFFFF',
        'bg-secondary': '#F2F2F7',
        'bg-tertiary': 'rgba(0, 0, 0, 0.03)',
        'bg-hover': 'rgba(0, 0, 0, 0.03)',
        'bg-active': '#EFEFEF',
        'bg-disabled': '#F5F5F5',

        # 漸變背景
        'bg-gradient-start': '#FFFFFF',
        'bg-gradient-end': '#FAFAFA',
        'bg-card-gradient': 'linear-gradient(180deg, #FFFFFF 0%, #FAFAFA 100%)',

        # === 文字顏色系統 ===
        'text-primary': '#1D1D1F',       # 主要文字
        'text-secondary': '#86868B',     # 次要文字
        'text-muted': '#AEAEB2',         # 輔助文字
        'text-placeholder': '#C0C0C0',   # 佔位符
        'text-inverse': '#FFFFFF',       # 反色文字
        'text-link': '#DC2626',          # 鏈接文字

        # === 邊框顏色系統 ===
        'border-default': 'rgba(0, 0, 0, 0.06)',
        'border-strong': 'rgba(0, 0, 0, 0.12)',
        'border': 'rgba(0, 0, 0, 0.06)',
        'border-light': 'rgba(0, 0, 0, 0.04)',
        'border-focus': '#DC2626',
        'border-hover': 'rgba(0, 0, 0, 0.1)',
        
        # === 主色調系統 (紅色) ===
        'primary-50': '#FEF2F2',
        'primary-100': '#FEE2E2',
        'primary-200': '#FECACA',
        'primary-300': '#FCA5A5',
        'primary-400': '#F87171',
        'primary-500': '#EF4444',        # 主色
        'primary-600': '#DC2626',        # 主色深色
        'primary-700': '#B91C1C',        # 懸浮色
        'primary-800': '#991B1B',
        'primary-900': '#7F1D1D',
        
        'primary-red': '#DC2626',
        'primary-red-hover': '#B91C1C',
        'accent-primary': '#DC2626',
        'accent-primary-hover': '#B91C1C',
        'accent-light': '#FEF2F2',
        
        # === 語義化顏色系統 ===
        # 成功 (綠色)
        'success-50': '#F0FDF4',
        'success-100': '#DCFCE7',
        'success-500': '#22C55E',
        'success-600': '#16A34A',
        'success': '#22C55E',
        'accent-success': '#22C55E',
        'accent-success-light': '#DCFCE7',
        
        # 信息 (藍色)
        'info-50': '#EFF6FF',
        'info-100': '#DBEAFE',
        'info-500': '#3B82F6',
        'info-600': '#2563EB',
        'info': '#3B82F6',
        'accent-info': '#3B82F6',
        'accent-info-light': '#DBEAFE',
        
        # 警告 (橙色)
        'warning-50': '#FFFBEB',
        'warning-100': '#FEF3C7',
        'warning-500': '#F59E0B',
        'warning-600': '#D97706',
        'warning': '#F59E0B',
        'accent-warning': '#F59E0B',
        'accent-warning-light': '#FEF3C7',
        
        # 錯誤 (紅色)
        'danger-50': '#FEF2F2',
        'danger-100': '#FEE2E2',
        'danger-500': '#EF4444',
        'danger-600': '#DC2626',
        'danger': '#EF4444',
        'accent-danger': '#EF4444',
        'accent-danger-light': '#FEE2E2',
        
        # === 輔助色 ===
        'logo-bg': '#DC2626',
        'user-avatar-bg': '#333333',
        
        # === 陰影系統 (極簡 - 無陰影) ===
        'shadow-xs': 'none',
        'shadow-sm': 'none',
        'shadow-md': 'none',
        'shadow-lg': 'none',
        'shadow-xl': 'none',
        'shadow-hover': 'none',
        'shadow-card': 'none',
        'shadow-card-hover': 'none',

        # === 狀態色 ===
        'state-hover': 'rgba(0, 0, 0, 0.03)',
        'state-active': 'rgba(0, 0, 0, 0.06)',
        'state-focus': 'rgba(220, 38, 38, 0.08)',
        'state-disabled': 'rgba(0, 0, 0, 0.02)',
    }

    DARK_COLORS = {
        # === 背景顏色系統 ===
        'bg-main': '#1C1C1E',
        'bg-card': 'rgba(44, 44, 46, 0.72)',
        'bg-sidebar': 'rgba(0, 0, 0, 0.85)',
        'bg-drop-area': 'rgba(30, 30, 30, 0.5)',
        'bg-primary': '#2C2C2E',
        'bg-secondary': '#1C1C1E',
        'bg-tertiary': 'rgba(255, 255, 255, 0.05)',
        'bg-hover': 'rgba(255, 255, 255, 0.05)',
        'bg-active': '#3D3D3D',
        'bg-disabled': '#1A1A1A',

        # 漸變背景
        'bg-gradient-start': '#2C2C2E',
        'bg-gradient-end': '#1C1C1E',
        'bg-card-gradient': 'linear-gradient(180deg, #2C2C2E 0%, #1C1C1E 100%)',

        # === 文字顏色系統 ===
        'text-primary': '#F5F5F7',
        'text-secondary': '#98989D',
        'text-muted': '#636366',
        'text-placeholder': '#48484A',
        'text-inverse': '#1C1C1E',
        'text-link': '#F87171',

        # === 邊框顏色系統 ===
        'border-default': 'rgba(255, 255, 255, 0.08)',
        'border-strong': 'rgba(255, 255, 255, 0.15)',
        'border': 'rgba(255, 255, 255, 0.08)',
        'border-light': 'rgba(255, 255, 255, 0.05)',
        'border-focus': '#F87171',
        'border-hover': 'rgba(255, 255, 255, 0.12)',
        
        # === 主色調系統 ===
        'primary-50': '#7F1D1D',
        'primary-100': '#991B1B',
        'primary-200': '#B91C1C',
        'primary-300': '#DC2626',
        'primary-400': '#EF4444',
        'primary-500': '#F87171',
        'primary-600': '#FCA5A5',
        'primary-700': '#FECACA',
        'primary-800': '#FEE2E2',
        'primary-900': '#FEF2F2',
        
        'primary-red': '#F87171',
        'primary-red-hover': '#EF4444',
        'accent-primary': '#F87171',
        'accent-primary-hover': '#EF4444',
        'accent-light': '#7F1D1D',
        
        # === 語義化顏色系統 ===
        'success-50': '#14532D',
        'success-100': '#166534',
        'success-500': '#4ADE80',
        'success-600': '#22C55E',
        'success': '#4ADE80',
        'accent-success': '#4ADE80',
        'accent-success-light': '#14532D',
        
        'info-50': '#1E3A8A',
        'info-100': '#1E40AF',
        'info-500': '#60A5FA',
        'info-600': '#3B82F6',
        'info': '#60A5FA',
        'accent-info': '#60A5FA',
        'accent-info-light': '#1E3A8A',
        
        'warning-50': '#78350F',
        'warning-100': '#92400E',
        'warning-500': '#FBBF24',
        'warning-600': '#F59E0B',
        'warning': '#FBBF24',
        'accent-warning': '#FBBF24',
        'accent-warning-light': '#78350F',
        
        'danger-50': '#7F1D1D',
        'danger-100': '#991B1B',
        'danger-500': '#F87171',
        'danger-600': '#EF4444',
        'danger': '#F87171',
        'accent-danger': '#F87171',
        'accent-danger-light': '#7F1D1D',
        
        # === 輔助色 ===
        'logo-bg': '#DC2626',
        'user-avatar-bg': '#333333',
        
        # === 陰影系統 ===
        'shadow-xs': '0 1px 2px rgba(0, 0, 0, 0.3)',
        'shadow-sm': '0 1px 3px rgba(0, 0, 0, 0.4), 0 1px 2px rgba(0, 0, 0, 0.3)',
        'shadow-md': '0 4px 6px -1px rgba(0, 0, 0, 0.5), 0 2px 4px -1px rgba(0, 0, 0, 0.4)',
        'shadow-lg': '0 10px 15px -3px rgba(0, 0, 0, 0.5), 0 4px 6px -2px rgba(0, 0, 0, 0.4)',
        'shadow-xl': '0 20px 25px -5px rgba(0, 0, 0, 0.5), 0 10px 10px -5px rgba(0, 0, 0, 0.4)',
        'shadow-hover': '0 10px 20px rgba(0, 0, 0, 0.5)',
        'shadow-card': '0 2px 8px rgba(0, 0, 0, 0.3)',
        'shadow-card-hover': '0 8px 24px rgba(0, 0, 0, 0.4)',
        
        # === 狀態色 ===
        'state-hover': 'rgba(255, 255, 255, 0.05)',
        'state-active': 'rgba(255, 255, 255, 0.1)',
        'state-focus': 'rgba(248, 113, 113, 0.2)',
        'state-disabled': 'rgba(255, 255, 255, 0.02)',
    }

    SPACING = {
        'xs': '4px',
        'sm': '8px',
        'md': '16px',
        'lg': '24px',
        'xl': '32px',
        '2xl': '48px',
        '3xl': '64px',
        'space-1': '4px',
        'space-2': '8px',
        'space-3': '12px',
        'space-4': '16px',
        'space-6': '24px',
        'space-8': '32px',
    }

    RADIUS = {
        'none': '0px',
        'sm': '4px',
        'md': '8px',
        'lg': '12px',
        'xl': '16px',
        'full': '9999px',
        'radius-sm': '4px',
        'radius-md': '8px',
        'radius-lg': '12px',
        'radius-xl': '16px',
        'radius-full': '9999px',
    }

    FONT_SIZES = {
        # 基于 4px 网格的字体系统
        'text-xs': '11px',       # 极小文字
        'text-sm': '13px',       # 小文字
        'text-base': '14px',     # 标准正文
        'text-lg': '16px',       # 大正文
        'text-xl': '20px',       # 小标题
        'text-2xl': '24px',      # 副标题
        'text-3xl': '30px',      # 标题
        'text-4xl': '36px',      # 大标题
        'text-5xl': '48px',      # 页面标题
    }

    _instance: Optional['ThemeManager'] = None
    _current_theme: Theme = Theme.LIGHT

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._current_theme = Theme.LIGHT
            self._load_theme_from_settings()
            self._apply_theme()

    @property
    def current_theme(self) -> Theme:
        return self._current_theme

    @property
    def colors(self) -> dict:
        if self._current_theme == Theme.DARK:
            return self.DARK_COLORS
        return self.LIGHT_COLORS

    def set_theme(self, theme: Theme, save: bool = True):
        self._current_theme = theme
        self._apply_theme()
        if save:
            self._save_theme_to_settings()

    def _load_theme_from_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    theme_value = settings.get("theme", "light")
                    if theme_value == "dark":
                        self._current_theme = Theme.DARK
                    else:
                        self._current_theme = Theme.LIGHT
            except Exception:
                pass

    def _save_theme_to_settings(self):
        settings = {}
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
            except Exception:
                pass
        settings["theme"] = self._current_theme.value
        try:
            with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save theme setting: {e}")

    def toggle_theme(self):
        if self._current_theme == Theme.LIGHT:
            self.set_theme(Theme.DARK)
        else:
            self.set_theme(Theme.LIGHT)

    def _apply_theme(self):
        app = QApplication.instance()
        if app:
            app.setStyleSheet(self.get_stylesheet())

    def get_color(self, name: str) -> str:
        return self.colors.get(name, '#000000')

    def get_stylesheet(self) -> str:
        c = self.colors
        s = self.SPACING
        r = self.RADIUS
        f = self.FONT_SIZES

        return f'''
QWidget {{
    font-family: "Inter Variable", "Inter", "SF Pro Display", "PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif;
    font-size: {f['text-base']};
    color: {c['text-primary']};
    background-color: transparent;
}}

QMainWindow {{
    background-color: {c['bg-main']};
}}

QLabel {{
    background-color: transparent;
    padding: 0;
}}

/* 主標題樣式 - 匹配 Pencil spec */
QLabel#headerTitle {{
    font-size: 32px;
    font-weight: 600;
    color: {c['text-primary']};
    letter-spacing: -1px;
    line-height: 1.3;
}}

/* 區塊標題樣式 */
QLabel#sectionTitle {{
    font-size: {f['text-lg']};
    font-weight: 600;
    color: {c['text-primary']};
    letter-spacing: 0.02em;
    line-height: 1.4;
}}

/* 卡片標題樣式 */
QLabel#cardTitle {{
    font-size: {f['text-lg']};
    font-weight: 600;
    color: {c['text-primary']};
    letter-spacing: 0.04em;
    line-height: 1.4;
}}

/* 英文標籤樣式 */
QLabel#englishLabel {{
    font-family: "Space Grotesk", "Inter Variable", "Inter", "SF Pro Display", sans-serif;
    font-size: {f['text-xs']};
    font-weight: 500;
    color: {c['text-muted']};
    letter-spacing: 0.08em;
    text-transform: uppercase;
}}

QLabel#mutedText {{
    font-size: {f['text-sm']};
    color: {c['text-muted']};
    line-height: 1.5;
}}

QPushButton {{
    background-color: {c['bg-primary']};
    color: {c['text-primary']};
    border: 1px solid {c['border']};
    border-radius: {r['radius-md']};
    padding: {s['space-2']} {s['space-4']};
    font-size: {f['text-sm']};
    font-weight: 500;
    letter-spacing: 0.02em;
    min-height: 36px;
}}

QPushButton:hover {{
    background-color: {c['bg-hover']};
    border-color: {c['border']};
}}

QPushButton:pressed {{
    background-color: {c['bg-tertiary']};
}}

QPushButton:disabled {{
    background-color: {c['bg-tertiary']};
    color: {c['text-muted']};
    border-color: {c['border-light']};
}}

QPushButton:focus {{
    outline: 2px solid {c['accent-primary']};
    outline-offset: 2px;
}}

QPushButton#primaryButton {{
    background-color: {c['accent-primary']};
    color: {c['text-inverse']};
    border: none;
    font-weight: 600;
    letter-spacing: 0.03em;
    font-size: {f['text-base']};
}}

QPushButton#primaryButton:hover {{
    background-color: {c['accent-primary-hover']};
}}

QPushButton#primaryButton:pressed {{
    background-color: {c['accent-primary-hover']};
}}

QPushButton#primaryButton:disabled {{
    background-color: {c['text-muted']};
}}

QPushButton#secondaryButton {{
    background-color: {c['bg-tertiary']};
    color: {c['text-secondary']};
    border: 1px solid {c['border']};
}}

QPushButton#secondaryButton:hover {{
    background-color: {c['bg-hover']};
    border-color: {c['border-hover']};
}}

QPushButton#iconButton {{
    background-color: transparent;
    border: none;
    border-radius: {r['radius-md']};
    padding: {s['space-2']};
    min-width: 36px;
    max-width: 36px;
    min-height: 36px;
    max-height: 36px;
}}

QPushButton#iconButton:hover {{
    background-color: {c['bg-hover']};
}}

QLineEdit {{
    background-color: {c['bg-primary']};
    border: 1px solid {c['border']};
    border-radius: {r['radius-md']};
    padding: {s['space-2']} {s['space-3']};
    font-size: {f['text-base']};
    selection-background-color: {c['accent-primary']};
    selection-color: {c['text-inverse']};
}}

QLineEdit:focus {{
    border-color: {c['accent-primary']};
    outline: 2px solid {c['accent-primary']};
    outline-offset: 2px;
}}

QComboBox {{
    background-color: {c['bg-primary']};
    border: 1px solid {c['border']};
    border-radius: {r['radius-md']};
    padding: {s['space-2']} {s['space-3']};
    font-size: {f['text-base']};
    min-height: 32px;
}}

QComboBox:hover {{
    border-color: {c['text-muted']};
}}

QComboBox:focus {{
    border-color: {c['accent-primary']};
    outline: 2px solid {c['accent-primary']};
    outline-offset: 2px;
}}

QProgressBar {{
    background-color: {c['bg-tertiary']};
    border: none;
    border-radius: {r['radius-sm']};
    height: 8px;
    text-align: center;
}}

QProgressBar::chunk {{
    background-color: {c['accent-primary']};
    border-radius: {r['radius-sm']};
}}

QScrollBar:vertical {{
    background-color: transparent;
    width: 8px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background-color: {c['text-muted']};
    min-height: 30px;
    border-radius: 4px;  /* 滾動條保持圓角 */
}}

QScrollBar::handle:vertical:hover {{
    background-color: {c['text-secondary']};
}}

QGroupBox {{
    background-color: {c['bg-primary']};
    border: 1px solid {c['border']};
    border-radius: {r['radius-lg']};
    margin-top: 16px;
    padding: {s['space-4']};
    padding-top: 24px;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 {s['space-2']};
    color: {c['text-secondary']};
    font-weight: 500;
    background-color: {c['bg-primary']};
}}

QTabWidget::pane {{
    background-color: {c['bg-primary']};
    border: 1px solid {c['border']};
    border-radius: {r['radius-md']};
    border-top-left-radius: 0;
}}

QTabBar::tab {{
    background-color: {c['bg-tertiary']};
    border: 1px solid {c['border']};
    border-bottom: none;
    border-top-left-radius: {r['radius-md']};
    border-top-right-radius: {r['radius-md']};
    padding: {s['space-2']} {s['space-4']};
    margin-right: 2px;
}}

QTabBar::tab:selected {{
    background-color: {c['bg-primary']};
    border-bottom: 2px solid {c['accent-primary']};
}}

QFrame#card {{
    background-color: {c['bg-card']};
    border: 1px solid {c['border']};
    border-radius: {r['radius-lg']};
}}

QFrame#dropZone {{
    background-color: {c['bg-drop-area']};
    border: none;
    border-radius: {r['radius-md']};
}}

NavigationRail {{
    background-color: {c['bg-sidebar']};
}}

NavigationRail QPushButton {{
    background-color: transparent;
    border: none;
    padding: 0;
    min-height: 40px;
    font-size: 18px;
    font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
    border-radius: {r['radius-md']};
}}

UploadCard {{
    background-color: {c['bg-card']};
    border: 1px solid {c['border-default']};
    border-radius: {r['radius-lg']};
}}
'''
