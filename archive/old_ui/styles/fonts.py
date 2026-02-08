"""
字体管理模块 - Apple 極簡風格版本

字體搭配：
- 標題/按鈕：Space Grotesk - 幾何無襯線，現代感
- 正文/UI：Inter - 高可讀性，Apple 風格
- 中文回退：PingFang SC / Microsoft YaHei
- 代碼/數據：JetBrains Mono - 專業等寬
"""
import os
from PyQt6.QtGui import QFontDatabase, QFont
from PyQt6.QtWidgets import QApplication


# === 字體文件路徑配置 ===
# 字體應放置在 resources/fonts/ 目錄下
FONT_PATHS = {
    'space_grotesk': 'resources/fonts/SpaceGrotesk-VariableFont_wght.ttf',
    'inter': 'resources/fonts/Inter-VariableFont_opsz,wght.ttf',
    'jetbrains_mono': 'resources/fonts/JetBrainsMono-Regular.ttf',
    # 保留舊字體向後兼容
    'source_han_serif': 'resources/fonts/SourceHanSerifCN-Bold.otf',
    'lxgw_wenkai': 'resources/fonts/LXGWWenKai-Regular.ttf',
    'cactus_classical': 'resources/fonts/CactusClassicalSerif-Regular.ttf',
    'sora': 'resources/fonts/Sora-VariableFont_wght.ttf',
    'ibm_plex_mono': 'resources/fonts/IBMPlexMono-Regular.ttf',
}

# === 字體族配置（按優先順序）===
# 系統已安裝字體優先，其次是項目自帶字體
FONT_FAMILIES = {
    # 標題/展示：Space Grotesk（幾何無襯線，現代感）
    'chinese-display': [
        'Space Grotesk',             # 主標題字體
        'Inter Variable',            # 備選（Qt 註冊名）
        'Inter',                     # 備選
        'SF Pro Display',            # macOS 系統
        'PingFang SC',               # 中文備選
        'Microsoft YaHei',
        'sans-serif'
    ],

    # 正文：Inter（高可讀性，Apple 風格）
    'chinese-body': [
        'Inter Variable',            # Variable font（Qt 註冊名）
        'Inter',                     # 備選
        'SF Pro Text',               # macOS 系統
        'PingFang SC',               # 中文備選
        'Microsoft YaHei',
        'Hiragino Sans GB',
        'sans-serif'
    ],

    # UI 元素：Inter
    'chinese-ui': [
        'Inter Variable',
        'Inter',
        'SF Pro Text',
        'PingFang SC',
        'Microsoft YaHei',
        'Hiragino Sans GB',
        'sans-serif'
    ],

    # 英文展示：Space Grotesk
    'latin-display': [
        'Space Grotesk',
        'Inter Variable',
        'Inter',
        'SF Pro Display',
        'sans-serif'
    ],

    # 英文正文：Inter
    'latin-body': [
        'Inter Variable',
        'Inter',
        'SF Pro Text',
        'sans-serif'
    ],

    # 數據/代碼：等寬字體
    'data': [
        'JetBrains Mono',
        'SF Mono',
        'Fira Code',
        'Monaco',
        'Consolas',
        'monospace'
    ],

    # 向後兼容
    'ui': ['Inter Variable', 'Inter', 'PingFang SC', 'Microsoft YaHei', 'sans-serif'],
}

# === 字体大小系统 (基于 4px 网格) ===
FONT_SIZES = {
    # 大標題（Display）
    'display': 36,      # 頁面主標題
    'display-sm': 30,   # 稍小主標題
    'title': 24,        # 區塊標題
    'subtitle': 20,     # 副標題

    # 內容層級
    'heading': 18,      # 段落標題
    'subheading': 16,   # 小標題
    'body-large': 15,   # 大正文
    'body': 14,         # 標準正文
    'body-small': 13,   # 小正文

    # 輔助文字
    'caption': 12,      # 說明文字
    'caption-small': 11, # 小說明
    'small': 10,        # 最小文字
    'tiny': 9,          # 極小文字
}

# === 字重常量 ===
FONT_WEIGHTS = {
    'thin': 100,
    'extra-light': 200,
    'light': 300,
    'regular': 400,
    'medium': 500,
    'semi-bold': 600,
    'bold': 700,
    'extra-bold': 800,
    'black': 900,
}

# === 字間距系統 ===
LETTER_SPACING = {
    'tight': -0.02,      # 緊湊 - 大標題
    'normal': 0,         # 正常
    'wide': 0.02,        # 寬鬆 - 小標題
    'wider': 0.04,       # 更寬 - 標籤
    'widest': 0.08,      # 最寬 - 裝飾文字
}

# === 行高系統 ===
LINE_HEIGHT = {
    'none': 1,
    'tight': 1.2,        # 標題（襯線字體可以更緊）
    'snug': 1.4,         # 小標題
    'normal': 1.6,       # 正文（文楷需要稍寬行高）
    'relaxed': 1.75,     # 寬鬆 - 長文本
    'loose': 2,          # 很寬鬆
}

# === 字体层级系统 - 學術風格 ===
FONT_STYLES = {
    # Display 层级 - 頁面主標題（Space Grotesk Bold）
    'display-large': {
        'size': 'display', 'weight': 'bold', 'family': 'chinese-display',
        'spacing': 'tight', 'line_height': 'tight'
    },
    'display': {
        'size': 'display-sm', 'weight': 'bold', 'family': 'chinese-display',
        'spacing': 'tight', 'line_height': 'tight'
    },
    'display-small': {
        'size': 'title', 'weight': 'semi-bold', 'family': 'chinese-display',
        'spacing': 'normal', 'line_height': 'tight'
    },

    # Headline 层级 - 區塊標題（Space Grotesk SemiBold）
    'headline-large': {
        'size': 'heading', 'weight': 'semi-bold', 'family': 'chinese-display',
        'spacing': 'normal', 'line_height': 'snug'
    },
    'headline': {
        'size': 'subheading', 'weight': 'semi-bold', 'family': 'chinese-display',
        'spacing': 'normal', 'line_height': 'snug'
    },
    'headline-small': {
        'size': 'body-large', 'weight': 'semi-bold', 'family': 'chinese-display',
        'spacing': 'normal', 'line_height': 'snug'
    },

    # Title 层级 - 卡片標題等（Inter Medium）
    'title-large': {
        'size': 'body-large', 'weight': 'medium', 'family': 'chinese-ui',
        'spacing': 'normal', 'line_height': 'snug'
    },
    'title': {
        'size': 'body', 'weight': 'medium', 'family': 'chinese-ui',
        'spacing': 'normal', 'line_height': 'snug'
    },
    'title-small': {
        'size': 'body-small', 'weight': 'medium', 'family': 'chinese-ui',
        'spacing': 'normal', 'line_height': 'normal'
    },

    # Body 层级 - 正文（Inter Regular）
    'body-large': {
        'size': 'body-large', 'weight': 'regular', 'family': 'chinese-body',
        'spacing': 'normal', 'line_height': 'normal'
    },
    'body': {
        'size': 'body', 'weight': 'regular', 'family': 'chinese-body',
        'spacing': 'normal', 'line_height': 'normal'
    },
    'body-small': {
        'size': 'body-small', 'weight': 'regular', 'family': 'chinese-body',
        'spacing': 'normal', 'line_height': 'normal'
    },

    # Label 层级 - 標籤、按鈕（Space Grotesk Medium）
    'label-large': {
        'size': 'body', 'weight': 'medium', 'family': 'latin-display',
        'spacing': 'wide', 'line_height': 'none'
    },
    'label': {
        'size': 'body-small', 'weight': 'medium', 'family': 'latin-display',
        'spacing': 'wide', 'line_height': 'none'
    },
    'label-small': {
        'size': 'caption', 'weight': 'medium', 'family': 'latin-display',
        'spacing': 'wide', 'line_height': 'none'
    },

    # Caption 层级 - 輔助說明（Inter Regular）
    'caption': {
        'size': 'caption', 'weight': 'regular', 'family': 'chinese-body',
        'spacing': 'normal', 'line_height': 'normal'
    },
    'caption-small': {
        'size': 'caption-small', 'weight': 'regular', 'family': 'chinese-body',
        'spacing': 'normal', 'line_height': 'normal'
    },

    # Data 层级 - 數據、代碼（JetBrains Mono）
    'data-large': {
        'size': 'body-large', 'weight': 'medium', 'family': 'data',
        'spacing': 'wide', 'line_height': 'normal'
    },
    'data': {
        'size': 'body', 'weight': 'regular', 'family': 'data',
        'spacing': 'wide', 'line_height': 'normal'
    },
    'data-small': {
        'size': 'caption', 'weight': 'regular', 'family': 'data',
        'spacing': 'wide', 'line_height': 'normal'
    },

    # 英文標籤 - 幾何無襯線（Space Grotesk）
    'english-label': {
        'size': 'caption', 'weight': 'medium', 'family': 'latin-display',
        'spacing': 'widest', 'line_height': 'none'
    },
    'english-caption': {
        'size': 'caption-small', 'weight': 'regular', 'family': 'latin-body',
        'spacing': 'wide', 'line_height': 'normal'
    },
}


# === 已加載字體緩存 ===
_loaded_fonts: set = set()


def load_custom_fonts() -> list:
    """加載自定義字體文件"""
    global _loaded_fonts
    loaded = []
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    for name, path in FONT_PATHS.items():
        if not os.path.isabs(path):
            full_path = os.path.join(base_dir, path)
        else:
            full_path = path
            
        if os.path.exists(full_path) and full_path not in _loaded_fonts:
            font_id = QFontDatabase.addApplicationFont(full_path)
            if font_id != -1:
                families = QFontDatabase.applicationFontFamilies(font_id)
                loaded.extend(families)
                _loaded_fonts.add(full_path)
                print(f"[Fonts] 已加載: {name} -> {families}")
            else:
                print(f"[Fonts] 加載失敗: {name} ({full_path})")
        elif full_path in _loaded_fonts:
            # 已加載，跳過
            pass
        else:
            print(f"[Fonts] 文件不存在: {name} ({full_path})")
            
    return loaded


def setup_application_fonts(app: QApplication = None):
    """設置應用程序字體"""
    load_custom_fonts()
    
    # 使用 Inter 作為默認字體
    font = QFont()
    font.setFamilies(FONT_FAMILIES['chinese-body'])
    font.setPointSize(FONT_SIZES['body'])
    font.setWeight(FONT_WEIGHTS['regular'])
    
    if app:
        app.setFont(font)
    else:
        QApplication.setFont(font)
    
    print(f"[Fonts] 應用默認字體: {font.family()} {font.pointSize()}pt")


def setup_ink_theme_fonts(app: QApplication = None):
    """
    設置東方雅韻主题字體
    
    字體搭配：
    - 標題/展示：霞鹜文楷 - 传统书法感
    - 正文：思源宋体 - 古籍正文风格
    - UI：PingFang SC / Inter - 现代无衬线
    """
    load_custom_fonts()
    
    # 東方雅韻专用字体族
    INK_FONTS = {
        'display': [
            'LXGW WenKai',           # 霞鹜文楷（主标题）
            'LXGWWenKai',
            'STKaiti',               # 华文楷体（备用）
            'KaiTi',
            'PingFang SC',
            'sans-serif'
        ],
        'body': [
            'Source Han Serif CN',    # 思源宋体（正文）
            'SourceHanSerifCN',
            'Noto Serif CJK SC',
            'Songti SC',              # 宋体（备用）
            'STSong',
            'SimSun',
            'PingFang SC',
            'sans-serif'
        ],
        'ui': [
            'PingFang SC',            # 苹方（UI）
            'SF Pro Display',
            'Inter',
            'Microsoft YaHei',
            'sans-serif'
        ]
    }
    
    # 更新字体族配置
    FONT_FAMILIES['ink-display'] = INK_FONTS['display']
    FONT_FAMILIES['ink-body'] = INK_FONTS['body']
    FONT_FAMILIES['ink-ui'] = INK_FONTS['ui']
    
    # 设置默认字体为思源宋体
    font = QFont()
    font.setFamilies(INK_FONTS['body'])
    font.setPointSize(14)
    font.setWeight(FONT_WEIGHTS['regular'])
    
    if app:
        app.setFont(font)
    else:
        QApplication.setFont(font)
    
    print("[Fonts] 東方雅韻字体已配置")
    print(f"  标题: {', '.join(INK_FONTS['display'][:3])}")
    print(f"  正文: {', '.join(INK_FONTS['body'][:3])}")
    print(f"  UI: {', '.join(INK_FONTS['ui'][:3])}")


def get_font(family_key: str = 'chinese-body', size_key: str = 'body', 
             weight: int = 400) -> QFont:
    """獲取指定樣式的字體"""
    font = QFont()
    families = FONT_FAMILIES.get(family_key, FONT_FAMILIES['chinese-body'])
    font.setFamilies(families)
    size = FONT_SIZES.get(size_key, FONT_SIZES['body'])
    font.setPointSize(size)
    font.setWeight(weight)
    return font


def get_style_font(style_name: str) -> QFont:
    """通過樣式名稱獲取字體（支持字間距）"""
    style = FONT_STYLES.get(style_name, FONT_STYLES['body'])
    size_key = style['size']
    weight_key = style['weight']
    family_key = style['family']
    
    weight = FONT_WEIGHTS.get(weight_key, 400)
    font = get_font(family_key, size_key, weight)
    
    # 設置字間距
    if 'spacing' in style:
        spacing_em = LETTER_SPACING.get(style['spacing'], 0)
        size_pt = FONT_SIZES.get(size_key, 14)
        letter_spacing = int(spacing_em * size_pt * 256)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, letter_spacing / 256)
    
    return font


def get_line_height(style_name: str) -> float:
    """獲取行高倍數"""
    style = FONT_STYLES.get(style_name, FONT_STYLES['body'])
    line_height_key = style.get('line_height', 'normal')
    return LINE_HEIGHT.get(line_height_key, 1.6)


# === 便捷的字體獲取函數 ===

def font_display() -> QFont:
    """Display 字體 - 頁面主標題（思源宋體 Bold）"""
    return get_style_font('display-large')


def font_title() -> QFont:
    """Title 字體 - 區塊標題（思源宋體 SemiBold）"""
    return get_style_font('display')


def font_subtitle() -> QFont:
    """Subtitle 字體 - 副標題（思源宋體 SemiBold）"""
    return get_style_font('display-small')


def font_title_large() -> QFont:
    """大標題字體（霞鹜文楷 Medium）"""
    return get_style_font('title-large')


def font_headline() -> QFont:
    """Headline 字體 - 段落標題（思源宋體 SemiBold）"""
    return get_style_font('headline-large')


def font_heading() -> QFont:
    """Heading 字體 - 小標題（思源宋體 SemiBold）"""
    return get_style_font('headline')


def font_body_large() -> QFont:
    """大正文字體（霞鹜文楷 Regular）"""
    return get_style_font('body-large')


def font_body() -> QFont:
    """正文字體（霞鹜文楷 Regular）"""
    return get_style_font('body')


def font_body_small() -> QFont:
    """小正文字體（霞鹜文楷 Regular）"""
    return get_style_font('body-small')


def font_label() -> QFont:
    """標籤字體（霞鹜文楷 Medium）"""
    return get_style_font('label-large')


def font_caption() -> QFont:
    """說明字體（霞鹜文楷 Regular）"""
    return get_style_font('caption')


def font_caption_small() -> QFont:
    """小說明字體（霞鹜文楷 Regular）"""
    return get_style_font('caption-small')


def font_small() -> QFont:
    """小號字體（JetBrains Mono）"""
    return get_style_font('data-small')


def font_data() -> QFont:
    """數據字體（JetBrains Mono）"""
    return get_style_font('data')


def font_data_medium() -> QFont:
    """中等數據字體（JetBrains Mono Medium）"""
    return get_style_font('data-large')


def font_data_small() -> QFont:
    """小數據字體（JetBrains Mono）"""
    return get_style_font('data-small')


def font_english_label() -> QFont:
    """英文標籤字體（Cactus Classical Serif）"""
    return get_style_font('english-label')


def font_english_caption() -> QFont:
    """英文說明字體（Cactus Classical Serif）"""
    return get_style_font('english-caption')


# === 工具函數 ===

def check_fonts_status() -> dict:
    """檢查字體狀態"""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    status = {}
    for name, path in FONT_PATHS.items():
        if not os.path.isabs(path):
            full_path = os.path.join(base_dir, path)
        else:
            full_path = path
        status[name] = {
            'path': full_path,
            'exists': os.path.exists(full_path),
            'loaded': full_path in _loaded_fonts
        }
    return status


def print_fonts_status():
    """打印字體狀態"""
    print("\n" + "="*60)
    print("字體狀態檢查")
    print("="*60)
    
    status = check_fonts_status()
    for name, info in status.items():
        exists = "✓" if info['exists'] else "✗"
        loaded = "已加載" if info['loaded'] else "未加載"
        print(f"{exists} {name:20s} - {loaded}")
        if not info['exists']:
            print(f"    路徑: {info['path']}")
    
    print("\n字體族配置:")
    for key, families in FONT_FAMILIES.items():
        print(f"  {key}: {', '.join(families[:3])}...")
    
    print("="*60 + "\n")


# === 向後兼容的別名 ===
font_heading = font_headline
get_ui_font = get_font


if __name__ == '__main__':
    # 測試字體加載
    import sys
    app = QApplication(sys.argv)
    setup_application_fonts(app)
    print_fonts_status()
