"""
Ink Theme - 東方雅韻设计系统
融合古籍美学与现代极简主义
"""
import os
import json
from enum import Enum
from typing import Optional
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor

from core.logging_config import get_logger

logger = get_logger("ink_theme")
SETTINGS_FILE = os.path.expanduser("~/.yindian_settings.json")


class ThemeMode(Enum):
    LIGHT = "light"
    DARK = "dark"


class InkTheme:
    """
    東方雅韻主题管理器
    
    设计哲学：
    - 宣纸为底：温暖米白，营造古籍氛围
    - 朱砂为缀：印章红色，点睛之笔
    - 墨色为文：深黑文字，清晰易读
    - 竹青为衬：淡雅青绿，层次分隔
    """

    # === 宣纸色系 ===
    PAPER_WHITE = "#F7F4ED"      # 宣纸米白（主背景）
    PAPER_CREAM = "#FAF8F3"      #  cream 白（卡片背景）
    PAPER_OLD = "#EDE8DD"        # 古旧宣纸（强调背景）
    
    # === 传统色 ===
    INK_BLACK = "#1A1A1A"        # 墨色（主文字）
    INK_LIGHT = "#4A4A4A"        # 淡墨（次要文字）
    INK_MUTED = "#8A8A8A"        # 灰墨（辅助文字）
    
    CINNABAR = "#C73E1D"         # 朱砂红（主强调色）
    CINNABAR_LIGHT = "#E85D3C"   # 浅朱砂（hover）
    CINNABAR_DARK = "#A03015"    # 深朱砂（pressed）
    CINNABAR_PALE = "#FDF2EF"    # 淡朱砂背景
    
    BAMBOO = "#7CB9A8"           # 竹青（成功/辅助）
    BAMBOO_LIGHT = "#9FD4C5"     # 浅竹青
    BAMBOO_PALE = "#E8F5F1"      # 淡竹青背景
    
    INDIGO = "#4A6741"           # 靛青（古籍封面色）
    INDIGO_LIGHT = "#6B8F5E"     # 浅靛青
    INDIGO_PALE = "#EEF3EC"      # 淡靛青背景
    
    GOLD = "#C9A961"             # 古金（装饰）
    GOLD_LIGHT = "#DCCBA3"       # 浅金
    
    # === 明暗主题色彩定义 ===
    LIGHT_COLORS = {
        # 背景系统
        'bg-main': '#F7F4ED',
        'bg-card': '#FAF8F3',
        'bg-elevated': '#FFFFFF',
        'bg-sidebar': '#1A1A1A',
        'bg-sidebar-hover': '#2A2A2A',
        'bg-drop-area': '#F0EDE6',
        'bg-hover': 'rgba(199, 62, 29, 0.04)',
        'bg-active': 'rgba(199, 62, 29, 0.08)',
        
        # 文字系统
        'text-primary': '#1A1A1A',
        'text-secondary': '#4A4A4A',
        'text-muted': '#8A8A8A',
        'text-placeholder': '#B8B8B8',
        'text-inverse': '#F7F4ED',
        'text-cinnabar': '#C73E1D',
        
        # 边框系统
        'border-default': 'rgba(0, 0, 0, 0.08)',
        'border-strong': 'rgba(0, 0, 0, 0.15)',
        'border-focus': '#C73E1D',
        'border-cinnabar': 'rgba(199, 62, 29, 0.3)',
        
        # 主色系统（朱砂）
        'primary': '#C73E1D',
        'primary-hover': '#E85D3C',
        'primary-pressed': '#A03015',
        'primary-pale': '#FDF2EF',
        
        # 语义颜色
        'success': '#7CB9A8',
        'success-pale': '#E8F5F1',
        'info': '#4A6741',
        'info-pale': '#EEF3EC',
        'warning': '#D4A574',
        'warning-pale': '#FBF3EC',
        'error': '#C73E1D',
        'error-pale': '#FDF2EF',
        
        # 装饰色
        'gold': '#C9A961',
        'gold-light': '#DCCBA3',
        
        # 阴影
        'shadow-sm': '0 1px 2px rgba(0, 0, 0, 0.04)',
        'shadow-md': '0 4px 12px rgba(0, 0, 0, 0.06)',
        'shadow-lg': '0 8px 24px rgba(0, 0, 0, 0.08)',
        'shadow-xl': '0 16px 48px rgba(0, 0, 0, 0.10)',
    }
    
    DARK_COLORS = {
        # 背景系统
        'bg-main': '#1A1814',
        'bg-card': '#242220',
        'bg-elevated': '#2E2C29',
        'bg-sidebar': '#0F0E0C',
        'bg-sidebar-hover': '#1F1E1C',
        'bg-drop-area': '#2A2824',
        'bg-hover': 'rgba(199, 62, 29, 0.08)',
        'bg-active': 'rgba(199, 62, 29, 0.12)',
        
        # 文字系统
        'text-primary': '#F7F4ED',
        'text-secondary': '#C8C4BC',
        'text-muted': '#8A8680',
        'text-placeholder': '#5A5854',
        'text-inverse': '#1A1A1A',
        'text-cinnabar': '#E85D3C',
        
        # 边框系统
        'border-default': 'rgba(255, 255, 255, 0.08)',
        'border-strong': 'rgba(255, 255, 255, 0.15)',
        'border-focus': '#E85D3C',
        'border-cinnabar': 'rgba(232, 93, 60, 0.4)',
        
        # 主色系统
        'primary': '#E85D3C',
        'primary-hover': '#F07A5E',
        'primary-pressed': '#C73E1D',
        'primary-pale': '#3D2520',
        
        # 语义颜色
        'success': '#7CB9A8',
        'success-pale': '#1E3D35',
        'info': '#8AB881',
        'info-pale': '#253820',
        'warning': '#D4A574',
        'warning-pale': '#3D3025',
        'error': '#E85D3C',
        'error-pale': '#3D2520',
        
        # 装饰色
        'gold': '#DCCBA3',
        'gold-light': '#C9A961',
        
        # 阴影
        'shadow-sm': '0 1px 2px rgba(0, 0, 0, 0.3)',
        'shadow-md': '0 4px 12px rgba(0, 0, 0, 0.4)',
        'shadow-lg': '0 8px 24px rgba(0, 0, 0, 0.5)',
        'shadow-xl': '0 16px 48px rgba(0, 0, 0, 0.6)',
    }

    # === 字体系统 ===
    FONTS = {
        'display': '"LXGW WenKai", "LXGWWenKai", "霞鹜文楷", "STKaiti", "KaiTi", serif',
        'body': '"Source Han Serif CN", "SourceHanSerifCN", "思源宋体", "Noto Serif CJK SC", "Songti SC", serif',
        'ui': '"SF Pro Display", "PingFang SC", "Microsoft YaHei", sans-serif',
        'mono': '"SF Mono", "JetBrains Mono", "Fira Code", monospace',
    }
    
    FONT_SIZES = {
        'xs': '11px',
        'sm': '13px',
        'base': '14px',
        'lg': '16px',
        'xl': '20px',
        '2xl': '24px',
        '3xl': '30px',
        '4xl': '36px',
    }
    
    SPACING = {
        'xs': '4px',
        'sm': '8px',
        'md': '12px',
        'lg': '16px',
        'xl': '24px',
        '2xl': '32px',
        '3xl': '48px',
    }
    
    RADIUS = {
        'sm': '6px',
        'md': '10px',
        'lg': '16px',
        'xl': '24px',
        'full': '9999px',
    }

    _instance: Optional['InkTheme'] = None
    _current_mode: ThemeMode = ThemeMode.LIGHT

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._current_mode = ThemeMode.LIGHT
            self._load_theme_from_settings()

    @property
    def colors(self) -> dict:
        return self.DARK_COLORS if self._current_mode == ThemeMode.DARK else self.LIGHT_COLORS

    @property
    def mode(self) -> ThemeMode:
        return self._current_mode

    def set_mode(self, mode: ThemeMode, save: bool = True):
        self._current_mode = mode
        if save:
            self._save_theme_to_settings()

    def toggle_mode(self):
        new_mode = ThemeMode.DARK if self._current_mode == ThemeMode.LIGHT else ThemeMode.LIGHT
        self.set_mode(new_mode)

    def _load_theme_from_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    theme_value = settings.get("ink_theme", "light")
                    self._current_mode = ThemeMode.DARK if theme_value == "dark" else ThemeMode.LIGHT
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
        settings["ink_theme"] = self._current_mode.value
        try:
            with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save theme: {e}")

    def get_color(self, name: str) -> str:
        return self.colors.get(name, '#000000')

    def get_stylesheet(self) -> str:
        """生成全局样式表"""
        c = self.colors
        f = self.FONTS
        fs = self.FONT_SIZES
        s = self.SPACING
        r = self.RADIUS
        
        return f'''
/* ========== 全局基础样式 ========== */
QWidget {{
    font-family: {f['body']};
    font-size: {fs['base']};
    color: {c['text-primary']};
    background-color: transparent;
}}

QMainWindow {{
    background-color: {c['bg-main']};
}}

/* ========== 文字样式 ========== */
QLabel {{
    background-color: transparent;
    padding: 0;
}}

/* 标题样式 - 使用文楷 */
QLabel#inkTitle {{
    font-family: {f['display']};
    font-size: {fs['3xl']};
    font-weight: 600;
    color: {c['text-primary']};
    letter-spacing: 0.05em;
}}

QLabel#inkSubtitle {{
    font-family: {f['body']};
    font-size: {fs['lg']};
    color: {c['text-secondary']};
    letter-spacing: 0.02em;
}}

QLabel#inkCaption {{
    font-family: {f['ui']};
    font-size: {fs['sm']};
    color: {c['text-muted']};
}}

/* ========== 按钮样式 ========== */
QPushButton {{
    font-family: {f['ui']};
    font-size: {fs['base']};
    font-weight: 500;
    border-radius: {r['md']};
    padding: {s['md']} {s['lg']};
    min-height: 40px;
    background-color: {c['bg-card']};
    color: {c['text-primary']};
    border: 1px solid {c['border-default']};
}}

QPushButton:hover {{
    background-color: {c['bg-hover']};
    border-color: {c['border-strong']};
}}

QPushButton:pressed {{
    background-color: {c['bg-active']};
}}

QPushButton:disabled {{
    background-color: {c['bg-main']};
    color: {c['text-muted']};
    border-color: {c['border-default']};
}}

/* 主按钮 - 朱砂风格 */
QPushButton#inkPrimary {{
    background-color: {c['primary']};
    color: {c['text-inverse']};
    border: none;
    font-weight: 600;
    letter-spacing: 0.08em;
}}

QPushButton#inkPrimary:hover {{
    background-color: {c['primary-hover']};
}}

QPushButton#inkPrimary:pressed {{
    background-color: {c['primary-pressed']};
}}

QPushButton#inkPrimary:disabled {{
    background-color: {c['text-muted']};
}}

/* 次要按钮 */
QPushButton#inkSecondary {{
    background-color: transparent;
    color: {c['text-secondary']};
    border: 1px solid {c['border-default']};
}}

QPushButton#inkSecondary:hover {{
    background-color: {c['bg-hover']};
    border-color: {c['border-strong']};
}}

/* 幽灵按钮 */
QPushButton#inkGhost {{
    background-color: transparent;
    border: none;
    color: {c['text-secondary']};
}}

QPushButton#inkGhost:hover {{
    background-color: {c['bg-hover']};
    color: {c['text-primary']};
}}

/* ========== 输入控件 ========== */
QLineEdit {{
    font-family: {f['body']};
    font-size: {fs['base']};
    background-color: {c['bg-elevated']};
    border: 1px solid {c['border-default']};
    border-radius: {r['md']};
    padding: {s['md']} {s['lg']};
    min-height: 40px;
    selection-background-color: {c['primary']};
    selection-color: {c['text-inverse']};
}}

QLineEdit:focus {{
    border-color: {c['border-focus']};
    background-color: {c['primary-pale']};
}}

QLineEdit:hover {{
    border-color: {c['border-strong']};
}}

QComboBox {{
    font-family: {f['body']};
    font-size: {fs['base']};
    background-color: {c['bg-elevated']};
    border: 1px solid {c['border-default']};
    border-radius: {r['md']};
    padding: {s['md']} {s['lg']};
    min-height: 40px;
}}

QComboBox:hover {{
    border-color: {c['border-strong']};
}}

QComboBox:focus {{
    border-color: {c['border-focus']};
}}

/* ========== 进度条 ========== */
QProgressBar {{
    background-color: {c['border-default']};
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
}}

QProgressBar::chunk {{
    background-color: {c['primary']};
    border-radius: 4px;
}}

/* ========== 滚动条 ========== */
QScrollBar:vertical {{
    background-color: transparent;
    width: 8px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background-color: {c['border-strong']};
    min-height: 30px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {c['text-muted']};
}}

/* ========== 卡片框架 ========== */
QFrame#inkCard {{
    background-color: {c['bg-card']};
    border: 1px solid {c['border-default']};
    border-radius: {r['lg']};
}}

QFrame#inkCard:hover {{
    border-color: {c['border-cinnabar']};
}}

/* ========== 自定义组件样式 ========== */
NavigationRail {{
    background-color: {c['bg-sidebar']};
}}

UploadCard {{
    background-color: {c['bg-card']};
    border: 1px solid {c['border-default']};
    border-radius: {r['lg']};
}}

UploadCard:hover {{
    border-color: {c['border-cinnabar']};
}}
'''


# 全局访问点
def get_ink_theme() -> InkTheme:
    return InkTheme()
