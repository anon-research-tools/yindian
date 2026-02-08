# -*- mode: python ; coding: utf-8 -*-
"""
引典 - PyInstaller Spec File (简化版)
打包核心应用，PaddleOCR模型在首次运行时自动下载
"""
import os
import sys
from pathlib import Path

# 获取项目目录
project_dir = os.path.dirname(os.path.abspath(SPECPATH))

# 收集数据文件
from PyInstaller.utils.hooks import collect_data_files, collect_all

# 收集必要的数据
whoosh_datas = collect_data_files('whoosh')
jinja2_datas = collect_data_files('jinja2')
openpyxl_datas = collect_data_files('openpyxl')
docx_datas = collect_data_files('docx')

# PyMuPDF数据
try:
    pymupdf_datas = collect_data_files('fitz')
except Exception:
    pymupdf_datas = []

# 收集cv2数据
try:
    cv2_datas, cv2_binaries, cv2_hiddenimports = collect_all('cv2')
except Exception:
    cv2_datas = []
    cv2_binaries = []
    cv2_hiddenimports = []

# 合并所有数据
all_datas = (
    whoosh_datas + jinja2_datas +
    openpyxl_datas + docx_datas +
    pymupdf_datas + cv2_datas +
    [
        ('export/templates', 'export/templates'),
        ('assets', 'assets'),
    ]
)

all_binaries = cv2_binaries

# 隐藏导入 - 精简版，不包含paddle相关
all_hiddenimports = cv2_hiddenimports + [
    # 图像处理
    'PIL',
    'PIL.Image',
    'PIL.ImageDraw',
    'PIL.ImageFont',
    'cv2',
    'numpy',

    # 搜索索引
    'whoosh',
    'whoosh.analysis',
    'whoosh.fields',
    'whoosh.index',
    'whoosh.qparser',
    'whoosh.query',
    'whoosh.scoring',
    'whoosh.filedb',
    'whoosh.filedb.filestore',
    'simhash',

    # 文档处理
    'fitz',
    'openpyxl',
    'openpyxl.workbook',
    'openpyxl.worksheet',
    'openpyxl.cell',
    'docx',
    'docx.shared',
    'docx.enum',
    'docx.oxml',
    'lxml',
    'lxml.etree',
    'lxml._elementpath',

    # 模板
    'jinja2',
    'jinja2.environment',
    'jinja2.loaders',

    # PyQt6
    'PyQt6',
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'PyQt6.sip',

    # 系统
    'psutil',
    'json',
    'logging',
    'hashlib',
    'concurrent',
    'concurrent.futures',
    'multiprocessing',
    'threading',
    'queue',

    # PaddleOCR (核心模块)
    'paddleocr',
    'paddle',
]

# 排除不需要的模块
excludes = [
    # 测试
    'pytest', 'pytest_qt', 'pytest_cov', 'pytest_asyncio',
    'mypy', 'coverage', 'hypothesis',
    'nose', 'nose2', 'tox',

    # 开发工具
    'black', 'flake8', 'pylint', 'isort',

    # 未使用的大型包
    'matplotlib', 'scipy', 'pandas', 'sympy',
    'tensorflow', 'torch', 'keras',

    # Jupyter
    'notebook', 'jupyter', 'IPython',

    # 调试
    'debugpy', 'pdb', 'pudb',

    # GUI工具包 (不需要的)
    'tkinter', 'wx', 'PySide2', 'PySide6',

    # Web框架
    'flask', 'django', 'tornado', 'aiohttp',
]

a = Analysis(
    ['main.py'],
    pathex=[project_dir],
    binaries=all_binaries,
    datas=all_datas,
    hiddenimports=all_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=2,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='引典',
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.icns',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=True,
    upx=False,
    upx_exclude=[],
    name='引典',
)

app = BUNDLE(
    coll,
    name='引典.app',
    icon='icon.icns',
    bundle_identifier='com.yindian.app',
    info_plist={
        'CFBundleName': '引典',
        'CFBundleDisplayName': '引典 - 古籍引文匹配系统',
        'CFBundleVersion': '2.0.0',
        'CFBundleShortVersionString': '2.0.0',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.15',
    },
)
