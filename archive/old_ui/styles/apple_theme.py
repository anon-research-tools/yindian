"""
Apple Design Theme - 苹果极简美学（精细打磨版）

设计原则：
- 4px 网格系统
- 完美的视觉层级
- 细腻的阴影和深度
- 流畅的动效
- 精致的边框处理
"""
from enum import Enum
from typing import Optional
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor


class AppleTheme:
    """
    Apple 风格主题 - 精细版
    
    所有数值基于 4px 网格系统
    """
    
    # === 背景色（更精细的层次）===
    BG_PRIMARY = "#FFFFFF"           # 纯白卡片
    BG_SECONDARY = "#F5F5F7"       # 页面背景
    BG_TERTIARY = "#FAFAFA"        # 悬停背景
    BG_QUATERNARY = "#E5E5EA"      # 按下背景
    
    # === 文字色（Apple 语义化颜色）===
    TEXT_PRIMARY = "#1D1D1F"       # 主要文字
    TEXT_SECONDARY = "#6E6E73"     # 次要文字
    TEXT_TERTIARY = "#A1A1A6"      # 辅助文字
    TEXT_QUATERNARY = "#C7C7CC"    # 占位符
    
    # === 强调色（更优雅的朱砂红）===
    ACCENT = "#C45C48"             # 主强调
    ACCENT_HOVER = "#B54A3D"       # 悬停
    ACCENT_PRESSED = "#9C3E32"     # 按下
    ACCENT_LIGHT = "#FDF6F5"       # 淡背景
    
    # === 辅助色 ===
    SUCCESS = "#34C759"            # 成功绿
    WARNING = "#FF9500"            # 警告橙
    ERROR = "#FF3B30"              # 错误红
    INFO = "#5856D6"               # 信息紫（古籍库用）
    
    # === 边框色（更微妙）===
    BORDER = "rgba(0, 0, 0, 0.06)"       # 默认边框
    BORDER_HOVER = "rgba(0, 0, 0, 0.12)" # 悬停边框
    BORDER_FOCUS = "rgba(196, 92, 72, 0.5)"  # 聚焦边框
    
    # === 阴影系统（多层细腻阴影）===
    SHADOW_SM = "0 0.5px 1px rgba(0, 0, 0, 0.04)"      # 微阴影
    SHADOW_MD = "0 2px 8px rgba(0, 0, 0, 0.04)"        # 小阴影
    SHADOW_LG = "0 4px 16px rgba(0, 0, 0, 0.06)"       # 中阴影
    SHADOW_XL = "0 8px 32px rgba(0, 0, 0, 0.08)"       # 大阴影
    SHADOW_HOVER = "0 8px 24px rgba(0, 0, 0, 0.08)"    # 悬停阴影
    
    # === 圆角系统（4px 网格）===
    RADIUS_XS = "4px"    # 2dp - 小按钮、标签
    RADIUS_SM = "8px"    # 4dp - 输入框
    RADIUS_MD = "12px"   # 6dp - 按钮
    RADIUS_LG = "16px"   # 8dp - 卡片
    RADIUS_XL = "20px"   # 10dp - 大卡片
    RADIUS_FULL = "9999px"  # 圆形
    
    # === 间距系统（4px 网格）===
    SPACE_1 = 4
    SPACE_2 = 8
    SPACE_3 = 12
    SPACE_4 = 16
    SPACE_5 = 20
    SPACE_6 = 24
    SPACE_8 = 32
    SPACE_10 = 40
    SPACE_12 = 48
    SPACE_16 = 64
    
    # === 字体系统（Apple 动态类型）===
    FONT_FAMILY = '"SF Pro Text", "SF Pro Display", "PingFang SC", -apple-system, BlinkMacSystemFont, sans-serif'
    FONT_FAMILY_MONO = '"SF Mono", "SFMono-Regular", monospace'
    
    # 字体大小
    FONT_SIZE_LARGE_TITLE = 34  # 大标题
    FONT_SIZE_TITLE_1 = 28      # 标题1
    FONT_SIZE_TITLE_2 = 22      # 标题2
    FONT_SIZE_TITLE_3 = 20      # 标题3
    FONT_SIZE_HEADLINE = 17     # Headline
    FONT_SIZE_BODY = 16         # 正文
    FONT_SIZE_CALLOUT = 15      # Callout
    FONT_SIZE_SUBHEAD = 14      # 副标题
    FONT_SIZE_FOOTNOTE = 13     # 脚注
    FONT_SIZE_CAPTION = 12      # 说明
    FONT_SIZE_CAPTION_2 = 11    # 小说明
    
    # 字重
    WEIGHT_ULTRA_LIGHT = 100
    WEIGHT_THIN = 200
    WEIGHT_LIGHT = 300
    WEIGHT_REGULAR = 400
    WEIGHT_MEDIUM = 500
    WEIGHT_SEMIBOLD = 600
    WEIGHT_BOLD = 700
    
    _instance: Optional['AppleTheme'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @property
    def colors(self):
        return {
            'bg-primary': self.BG_PRIMARY,
            'bg-secondary': self.BG_SECONDARY,
            'bg-tertiary': self.BG_TERTIARY,
            'bg-quaternary': self.BG_QUATERNARY,
            'text-primary': self.TEXT_PRIMARY,
            'text-secondary': self.TEXT_SECONDARY,
            'text-tertiary': self.TEXT_TERTIARY,
            'text-quaternary': self.TEXT_QUATERNARY,
            'accent': self.ACCENT,
            'accent-hover': self.ACCENT_HOVER,
            'accent-pressed': self.ACCENT_PRESSED,
            'accent-light': self.ACCENT_LIGHT,
            'border': self.BORDER,
            'border-hover': self.BORDER_HOVER,
            'border-focus': self.BORDER_FOCUS,
            'shadow-sm': self.SHADOW_SM,
            'shadow-md': self.SHADOW_MD,
            'shadow-lg': self.SHADOW_LG,
            'shadow-xl': self.SHADOW_XL,
            'shadow-hover': self.SHADOW_HOVER,
            'success': self.SUCCESS,
            'warning': self.WARNING,
            'error': self.ERROR,
            'info': self.INFO,
        }
    
    def get_stylesheet(self) -> str:
        """生成 Apple 风格样式表 - 精细版"""
        c = self.colors
        
        return f'''
/* ===== Apple Design System - Refined ===== */

QWidget {{
    font-family: {self.FONT_FAMILY};
    font-size: {self.FONT_SIZE_BODY}px;
    color: {c['text-primary']};
    background-color: transparent;
}}

QMainWindow {{
    background-color: {c['bg-secondary']};
}}

/* ===== 按钮 - 精致版 ===== */
QPushButton {{
    background-color: {c['accent']};
    color: white;
    border: none;
    border-radius: {self.RADIUS_MD};
    padding: 12px 24px;
    font-size: 15px;
    font-weight: {self.WEIGHT_MEDIUM};
    min-height: 44px;
    outline: none;
}}

QPushButton:hover {{
    background-color: {c['accent-hover']};
}}

QPushButton:pressed {{
    background-color: {c['accent-pressed']};
}}

QPushButton:disabled {{
    background-color: {c['text-quaternary']};
    color: white;
}}

QPushButton:focus {{
    outline: none;
}}

QPushButton#secondary {{
    background-color: transparent;
    color: {c['accent']};
    border: 1px solid {c['border']};
}}

QPushButton#secondary:hover {{
    background-color: rgba(196, 92, 72, 0.04);
    border-color: {c['accent']};
}}

QPushButton#ghost {{
    background-color: transparent;
    color: {c['text-secondary']};
    border: none;
    padding: 8px 16px;
}}

QPushButton#ghost:hover {{
    background-color: rgba(0, 0, 0, 0.03);
    color: {c['text-primary']};
}}

/* ===== 输入框 - 精致版 ===== */
QLineEdit {{
    background-color: {c['bg-primary']};
    border: 1px solid {c['border']};
    border-radius: {self.RADIUS_SM};
    padding: 10px 16px;
    font-size: 15px;
    min-height: 44px;
    selection-background-color: {c['accent-light']};
    selection-color: {c['accent']};
}}

QLineEdit:hover {{
    border-color: {c['border-hover']};
}}

QLineEdit:focus {{
    border-color: {c['accent']};
    background-color: {c['accent-light']};
}}

/* ===== 标签 - 精致层级 ===== */
QLabel {{
    background-color: transparent;
    border: none;
}}

QLabel#largeTitle {{
    font-size: {self.FONT_SIZE_LARGE_TITLE}px;
    font-weight: {self.WEIGHT_BOLD};
    color: {c['text-primary']};
    letter-spacing: -0.5px;
}}

QLabel#title1 {{
    font-size: {self.FONT_SIZE_TITLE_1}px;
    font-weight: {self.WEIGHT_BOLD};
    color: {c['text-primary']};
    letter-spacing: -0.3px;
}}

QLabel#title2 {{
    font-size: {self.FONT_SIZE_TITLE_2}px;
    font-weight: {self.WEIGHT_BOLD};
    color: {c['text-primary']};
}}

QLabel#title3 {{
    font-size: {self.FONT_SIZE_TITLE_3}px;
    font-weight: {self.WEIGHT_SEMIBOLD};
    color: {c['text-primary']};
}}

QLabel#headline {{
    font-size: {self.FONT_SIZE_HEADLINE}px;
    font-weight: {self.WEIGHT_SEMIBOLD};
    color: {c['text-primary']};
}}

QLabel#body {{
    font-size: {self.FONT_SIZE_BODY}px;
    font-weight: {self.WEIGHT_REGULAR};
    color: {c['text-primary']};
}}

QLabel#callout {{
    font-size: {self.FONT_SIZE_CALLOUT}px;
    font-weight: {self.WEIGHT_REGULAR};
    color: {c['text-secondary']};
}}

QLabel#subhead {{
    font-size: {self.FONT_SIZE_SUBHEAD}px;
    font-weight: {self.WEIGHT_REGULAR};
    color: {c['text-secondary']};
}}

QLabel#footnote {{
    font-size: {self.FONT_SIZE_FOOTNOTE}px;
    font-weight: {self.WEIGHT_REGULAR};
    color: {c['text-tertiary']};
}}

QLabel#caption {{
    font-size: {self.FONT_SIZE_CAPTION}px;
    font-weight: {self.WEIGHT_REGULAR};
    color: {c['text-tertiary']};
}}

/* ===== 卡片 - 精致阴影 ===== */
QFrame#card {{
    background-color: {c['bg-primary']};
    border-radius: {self.RADIUS_XL};
    border: 1px solid {c['border']};
}}

QFrame#card:hover {{
    border-color: {c['border-hover']};
}}

/* ===== 进度条 - 细腻 ===== */
QProgressBar {{
    background-color: rgba(0, 0, 0, 0.05);
    border: none;
    border-radius: 2px;
    height: 4px;
}}

QProgressBar::chunk {{
    background-color: {c['accent']};
    border-radius: 2px;
}}

/* ===== 滚动条 - 极简 ===== */
QScrollBar:vertical {{
    background-color: transparent;
    width: 8px;
    margin: 4px 0;
}}

QScrollBar::handle:vertical {{
    background-color: rgba(0, 0, 0, 0.12);
    border-radius: 4px;
    min-height: 40px;
    margin: 0 2px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: rgba(0, 0, 0, 0.2);
}}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{
    background: transparent;
    height: 0;
}}

/* ===== 自定义组件 ===== */
AppleNav {{
    background-color: #1C1C1E;
}}

AppleCard {{
    background-color: {c['bg-primary']};
    border-radius: {self.RADIUS_XL};
    border: 0.5px solid {c['border']};
}}

AppleUploadCard {{
    background-color: {c['bg-primary']};
    border-radius: {self.RADIUS_XL};
    border: 0.5px solid {c['border']};
}}

AppleUploadCard:hover {{
    border-color: rgba(196, 92, 72, 0.3);
}}
'''


def get_apple_theme() -> AppleTheme:
    return AppleTheme()
