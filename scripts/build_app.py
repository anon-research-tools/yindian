#!/usr/bin/env python3
"""
引典 - 打包脚本
将软件打包成可执行文件

使用方法:
    python build_app.py

输出:
    macOS: dist/引典.app
    Windows: dist/引典.exe
"""
import os
import sys
import subprocess
import shutil


def report_bundle_size(dist_path):
    """报告打包后的文件大小"""
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(dist_path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)

    size_mb = total_size / (1024 * 1024)
    print(f"\n打包完成! 总大小: {size_mb:.1f} MB")
    return size_mb


def get_excludes():
    """获取要排除的模块列表 - 优化版"""
    return [
        # ===== 测试框架 =====
        'pytest', 'pytest_qt', 'pytest_cov', 'pytest_asyncio',
        'mypy', 'coverage', 'hypothesis',
        'nose', 'nose2', 'tox',
        'unittest', 'unittest.mock',
        'test', 'tests', '_test', '_tests',
        'numpy.testing', 'numpy.tests',
        'PIL.tests', 'cv2.tests',

        # ===== 开发工具 =====
        'black', 'flake8', 'pylint', 'isort', 'autopep8',
        'yapf', 'pyflakes', 'pycodestyle', 'pydocstyle',
        'bandit', 'safety', 'pre_commit',

        # ===== 文档工具 =====
        'sphinx', 'docutils', 'alabaster',
        'numpydoc', 'sphinx_rtd_theme',

        # ===== 未使用的大型包 =====
        # 科学计算
        'matplotlib', 'matplotlib.pyplot',
        'scipy', 'scipy.stats', 'scipy.optimize',
        'pandas', 'pandas.core',
        'sympy', 'statsmodels',

        # 深度学习框架 (PaddlePaddle由paddleocr自带)
        'tensorflow', 'tensorflow_hub', 'tf_keras',
        'torch', 'torchvision', 'torchaudio',
        'keras', 'theano',
        'mxnet', 'caffe', 'onnx',

        # Jupyter/IPython
        'notebook', 'jupyter', 'jupyter_core', 'jupyter_client',
        'ipython', 'IPython', 'ipykernel', 'ipywidgets',
        'nbformat', 'nbconvert', 'traitlets',

        # ===== 调试工具 =====
        'debugpy', 'pdb', 'pudb', 'ipdb',
        'pydevd', 'pydevd_plugins',

        # ===== 未使用的编码 =====
        'encodings.cp1252', 'encodings.cp1251',
        'encodings.cp437', 'encodings.cp850',
        'encodings.iso8859_2', 'encodings.iso8859_15',

        # ===== 未使用的PIL插件 =====
        'PIL.ImageQt', 'PIL.ImageTk',
        'PIL.ImageGrab', 'PIL.ImageWin',
        'PIL.PSDraw', 'PIL.EpsImagePlugin',

        # ===== 未使用的GUI工具包 =====
        'tkinter', '_tkinter', 'Tkinter',
        'wx', 'wxPython',
        'gi', 'gi.repository',  # GTK
        'PySide2', 'PySide6',

        # ===== 网络相关 (不需要) =====
        'http.server', 'http.client',
        'ftplib', 'smtplib', 'poplib', 'imaplib', 'nntplib',
        'telnetlib', 'socketserver',
        'xmlrpc', 'xmlrpc.client', 'xmlrpc.server',

        # ===== 构建打包工具 =====
        'setuptools', 'distutils', 'pip', 'pip._internal',
        'wheel', 'pkg_resources', 'packaging.version',
        'ensurepip', 'venv', 'virtualenv',

        # ===== 不需要的标准库模块 =====
        'lib2to3', 'idlelib',
        'curses', '_curses',
        'turtledemo', 'turtle',
        'ctypes.test', 'sqlite3.test',
        'asyncio', 'concurrent.futures',
        'multiprocessing.dummy',

        # ===== 数据库驱动 (不需要) =====
        'psycopg2', 'pymysql', 'MySQLdb',
        'pyodbc', 'cx_Oracle',
        'motor', 'mongoengine',

        # ===== Web框架 (不需要) =====
        'flask', 'django', 'tornado', 'aiohttp',
        'fastapi', 'starlette', 'uvicorn',
        'bottle', 'cherrypy', 'pyramid',
        'requests_toolbelt', 'httpx',

        # ===== 其他未使用模块 =====
        'cProfile', 'profile', 'pstats',
        'timeit', 'trace',
        'xmlschema', 'defusedxml',
        'cryptography.hazmat.bindings._rust',
    ]


def get_collect_excludes():
    """获取要排除的数据收集列表"""
    return [
        # 排除测试数据
        '*/tests/*',
        '*/test/*',
        '*/_tests/*',
        '*/_test/*',
        '*/testing/*',

        # 排除文档
        '*/docs/*',
        '*/doc/*',
        '*/examples/*',
        '*/samples/*',

        # 排除开发文件
        '*.pyx',
        '*.pxd',
        '*.c',
        '*.cpp',
        '*.h',
        '*.hpp',

        # 排除不需要的资源
        '*/locale/*',
    ]


def main():
    # 确保在正确的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    print("=" * 50)
    print("引典 - 古籍引文匹配软件 打包工具")
    print("=" * 50)

    # 检查 PyInstaller
    try:
        import PyInstaller
        print(f"✓ PyInstaller 版本: {PyInstaller.__version__}")
    except ImportError:
        print("正在安装 PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

    # 清理旧的构建文件
    for d in ["build", "dist"]:
        if os.path.exists(d):
            print(f"清理 {d}/...")
            shutil.rmtree(d)

    # PyInstaller 参数
    app_name = "引典"

    pyinstaller_args = [
        "pyinstaller",
        "--name", app_name,
        "--windowed",  # GUI模式，不显示控制台
        "--noconfirm",  # 覆盖已有文件

        # 添加数据文件 (export templates for HTML reports)
        "--add-data", "export/templates:export/templates",
        "--add-data", "assets:assets",

        # 隐藏导入（确保所有模块被包含）
        "--hidden-import", "paddleocr",
        "--hidden-import", "paddle",
        "--hidden-import", "PIL",
        "--hidden-import", "cv2",
        "--hidden-import", "numpy",
        "--hidden-import", "whoosh",
        "--hidden-import", "whoosh.analysis",
        "--hidden-import", "whoosh.fields",
        "--hidden-import", "whoosh.index",
        "--hidden-import", "whoosh.qparser",
        "--hidden-import", "whoosh.query",
        "--hidden-import", "whoosh.scoring",
        "--hidden-import", "openpyxl",
        "--hidden-import", "docx",
        "--hidden-import", "fitz",

        # 入口文件
        "main.py",
    ]

    # 添加所有排除模块
    excludes = get_excludes()
    for module in excludes:
        pyinstaller_args.extend(["--exclude-module", module])

    # UPX 压缩配置
    upx_available = shutil.which('upx') is not None
    if upx_available:
        # 查找 UPX 路径
        upx_path = os.path.dirname(shutil.which('upx'))
        pyinstaller_args.extend([
            f'--upx-dir={upx_path}',
            '--upx-exclude=python*.dll',   # 排除Python DLL (压缩后可能出问题)
            '--upx-exclude=vcruntime*.dll',
            '--upx-exclude=Qt*.dll',        # Qt DLL压缩效果不好
            '--upx-exclude=*.pyd',          # Python扩展模块
        ])
        print(f"✓ UPX 压缩已启用 (路径: {upx_path})")
    else:
        print("提示: 安装 UPX 可进一步压缩文件体积 (预计减少 10-30%)")
        print("  macOS: brew install upx")
        print("  Windows: choco install upx")
        print("  Linux: apt install upx 或 yum install upx")

    # 优化标志
    pyinstaller_args.extend([
        '--optimize=2',  # Python 优化级别 (移除assert语句和__debug__代码)
        '--noupx',       # 默认禁用UPX，除非明确启用
    ])

    # 移除 --noupx 如果 UPX 可用
    if upx_available:
        pyinstaller_args = [arg for arg in pyinstaller_args if arg != '--noupx']

    # 仅在 Linux/macOS 上添加 strip 选项
    if sys.platform != "win32":
        pyinstaller_args.append('--strip')  # 移除调试符号

    # 添加数据收集排除
    collect_excludes = get_collect_excludes()
    for pattern in collect_excludes:
        pyinstaller_args.extend(['--exclude-module', pattern])

    # macOS 特定参数
    if sys.platform == "darwin":
        pyinstaller_args.extend([
            "--icon", "icon.icns" if os.path.exists("icon.icns") else "",
            "--osx-bundle-identifier", "com.yindian.app",
        ])
        # 移除空的 icon 参数
        pyinstaller_args = [x for x in pyinstaller_args if x]

    # Windows 特定参数
    elif sys.platform == "win32":
        if os.path.exists("icon.ico"):
            pyinstaller_args.extend(["--icon", "icon.ico"])

    print("\n开始打包...")
    print(f"命令: {' '.join(pyinstaller_args)}")
    print()

    # 执行打包
    result = subprocess.run(pyinstaller_args)

    if result.returncode == 0:
        print("\n" + "=" * 50)
        print("打包成功！")
        print("=" * 50)

        if sys.platform == "darwin":
            app_path = f"dist/{app_name}.app"
            print(f"\nmacOS 应用: {app_path}")
            print(f"\n运行方式:")
            print(f"  1. 双击 {app_path}")
            print(f"  2. 或拖动到「应用程序」文件夹")
            # 报告文件大小
            report_bundle_size(app_path)
        else:
            exe_path = f"dist/{app_name}.exe"
            print(f"\nWindows 可执行文件: {exe_path}")
            print(f"\n运行方式: 双击 {exe_path}")
            # 报告文件大小
            report_bundle_size("dist")

        # 优化提示
        print("\n" + "-" * 50)
        print("优化提示:")
        if not upx_available:
            print("  - 安装 UPX 可进一步减小体积 10-30%")
        print(f"  - 排除的模块数量: {len(excludes)}")
        print(f"  - 排除的数据模式数量: {len(get_collect_excludes())}")
        print("  - 使用 requirements-minimal.txt 可减少安装依赖")
        print("-" * 50)
    else:
        print("\n打包失败，请检查错误信息")
        sys.exit(1)


if __name__ == "__main__":
    main()
