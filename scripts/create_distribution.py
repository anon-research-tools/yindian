#!/usr/bin/env python3
"""
引典 - 跨平台分发包创建脚本
创建便携式分发包，包含所有必要的依赖和启动脚本
支持 macOS、Windows、Linux 三个平台
"""
import os
import sys
import shutil
import subprocess
import platform
import tarfile
from pathlib import Path
from datetime import datetime

VERSION = "2.0.0"
APP_NAME = "引典"

# 需要复制的源代码目录和文件
SOURCE_ITEMS = ["core", "ui", "models", "export", "docs", "main.py", "requirements-minimal.txt"]

# 核心依赖列表（用于启动脚本中安装）
CORE_DEPS = [
    "PyQt6",
    "paddleocr",
    "paddlepaddle",
    "PyMuPDF",
    "Whoosh",
    "simhash",
    "openpyxl",
    "python-docx",
    "Pillow",
    "psutil",
    "Jinja2",
    "lxml",
]


def get_size_mb(path: str) -> float:
    """获取目录或文件大小（MB）"""
    total = 0
    if os.path.isfile(path):
        return os.path.getsize(path) / (1024 * 1024)
    for dirpath, _, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if os.path.exists(fp):
                total += os.path.getsize(fp)
    return total / (1024 * 1024)


def get_project_root() -> Path:
    """获取项目根目录"""
    return Path(__file__).parent.parent.absolute()


def copy_source_files(dest_dir: Path, project_root: Path):
    """复制源代码文件到目标目录"""
    for item in SOURCE_ITEMS:
        src = project_root / item
        if src.exists():
            if src.is_dir():
                shutil.copytree(
                    src,
                    dest_dir / item,
                    ignore=shutil.ignore_patterns(
                        '__pycache__', '*.pyc', '.DS_Store', '*.egg-info', '.pytest_cache'
                    )
                )
            else:
                shutil.copy(src, dest_dir / item)

    # 复制 assets
    assets_src = project_root / "assets"
    if assets_src.exists():
        shutil.copytree(assets_src, dest_dir / "assets")


def create_macos_app(dist_dir: Path, project_root: Path) -> Path:
    """创建 macOS 应用包"""
    print("创建 macOS 应用包...")

    app_dir = dist_dir / f"{APP_NAME}.app"
    contents_dir = app_dir / "Contents"
    macos_dir = contents_dir / "MacOS"
    resources_dir = contents_dir / "Resources"

    # 清理旧的构建
    if app_dir.exists():
        shutil.rmtree(app_dir)

    # 创建目录结构
    for d in [macos_dir, resources_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # 复制图标
    icon_src = project_root / "icon.icns"
    if icon_src.exists():
        shutil.copy(icon_src, resources_dir / "icon.icns")

    # 复制源代码
    copy_source_files(resources_dir, project_root)

    # 创建 Info.plist
    info_plist = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDisplayName</key>
    <string>{APP_NAME}</string>
    <key>CFBundleExecutable</key>
    <string>{APP_NAME}</string>
    <key>CFBundleIconFile</key>
    <string>icon.icns</string>
    <key>CFBundleIdentifier</key>
    <string>com.yindian.app</string>
    <key>CFBundleName</key>
    <string>{APP_NAME}</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>{VERSION}</string>
    <key>CFBundleVersion</key>
    <string>{VERSION}</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
</dict>
</plist>
'''
    (contents_dir / "Info.plist").write_text(info_plist)

    # 创建启动脚本
    deps_str = " ".join(CORE_DEPS)
    launcher = f'''#!/bin/bash
# ===================================================
# 引典 (YinDian) - macOS 启动脚本
# 版本: {VERSION}
# ===================================================

# 获取应用路径
APP_PATH="$(cd "$(dirname "$0")/.." && pwd)"
RESOURCES="$APP_PATH/Resources"
VENV_DIR="$RESOURCES/venv"
LOG_FILE="$RESOURCES/install.log"

# 检查 Python 版本
check_python() {{
    if [ -f "$VENV_DIR/bin/python3" ]; then
        echo "$VENV_DIR/bin/python3"
        return 0
    fi
    for cmd in python3.12 python3.11 python3.10 python3.9 python3; do
        if command -v $cmd &> /dev/null; then
            version=$($cmd -c "import sys; print(f'{{sys.version_info.major}}.{{sys.version_info.minor}}')" 2>/dev/null)
            major=$(echo $version | cut -d. -f1)
            minor=$(echo $version | cut -d. -f2)
            if [ "$major" -ge 3 ] && [ "$minor" -ge 9 ]; then
                echo $(command -v $cmd)
                return 0
            fi
        fi
    done
    return 1
}}

# 检查依赖是否已安装
check_deps() {{
    local python="$1"
    "$python" -c "import PyQt6, paddleocr, fitz" 2>/dev/null
    return $?
}}

# 显示通知
notify() {{
    osascript -e "display notification \\"$1\\" with title \\"引典\\""
}}

# 在终端中运行安装（单窗口实时显示进度）
run_install_in_terminal() {{
    local python="$1"
    local icon_path="$RESOURCES/icon.icns"
    local install_script="$RESOURCES/install_deps.sh"

    # 先显示确认对话框
    local result=$(osascript << EOF
set iconPath to POSIX file "$icon_path"
tell application "System Events"
    activate
    display dialog "欢迎使用引典！

首次运行需要安装依赖组件：

  ⏱  预计需要 5-10 分钟
  🌐  需要网络连接
  ⚠️  安装过程中请勿关闭终端窗口

点击「开始安装」继续" with title "引典 v{VERSION} - 首次运行设置" buttons {{"取消", "开始安装"}} default button "开始安装" with icon file iconPath
    return button returned of result
end tell
EOF
)

    if [ "$result" != "开始安装" ]; then
        exit 0
    fi

    # 创建安装脚本
    cat > "$install_script" << 'INSTALL_SCRIPT_EOF'
#!/bin/bash
RESOURCES="$1"
PYTHON="$2"
VENV_DIR="$RESOURCES/venv"
LOG_FILE="$RESOURCES/install.log"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

clear
echo ""
echo -e "${{CYAN}}╔════════════════════════════════════════════════════════════════╗${{NC}}"
echo -e "${{CYAN}}║${{NC}}${{BOLD}}                                                                ${{NC}}${{CYAN}}║${{NC}}"
echo -e "${{CYAN}}║${{NC}}${{BOLD}}              引典 v{VERSION} - 首次运行设置                    ${{NC}}${{CYAN}}║${{NC}}"
echo -e "${{CYAN}}║${{NC}}${{BOLD}}                                                                ${{NC}}${{CYAN}}║${{NC}}"
echo -e "${{CYAN}}╚════════════════════════════════════════════════════════════════╝${{NC}}"
echo ""
echo -e "  ${{YELLOW}}正在安装必要的依赖组件，请勿关闭此窗口...${{NC}}"
echo -e "  预计需要 ${{BOLD}}5-10 分钟${{NC}}，取决于网络速度"
echo ""
echo -e "${{CYAN}}────────────────────────────────────────────────────────────────${{NC}}"
echo ""

# 步骤 1: 创建虚拟环境
if [ ! -d "$VENV_DIR" ]; then
    echo -e "  ${{BLUE}}⏳${{NC}} ${{BOLD}}[1/3]${{NC}} 创建 Python 虚拟环境..."
    if ! "$PYTHON" -m venv "$VENV_DIR" 2>&1; then
        echo -e "  ${{RED}}❌ 创建虚拟环境失败${{NC}}"
        echo ""
        echo "  按回车键退出..."
        read
        exit 1
    fi
    echo -e "  ${{GREEN}}✅${{NC}} ${{BOLD}}[1/3]${{NC}} 虚拟环境创建完成"
else
    echo -e "  ${{GREEN}}✅${{NC}} ${{BOLD}}[1/3]${{NC}} 虚拟环境已存在"
fi
echo ""

# 步骤 2: 升级 pip
echo -e "  ${{BLUE}}⏳${{NC}} ${{BOLD}}[2/3]${{NC}} 升级 pip..."
"$VENV_DIR/bin/pip" install --upgrade pip -q >> "$LOG_FILE" 2>&1
echo -e "  ${{GREEN}}✅${{NC}} ${{BOLD}}[2/3]${{NC}} pip 升级完成"
echo ""

# 步骤 3: 安装依赖
echo -e "  ${{BLUE}}⏳${{NC}} ${{BOLD}}[3/3]${{NC}} 安装核心依赖 (这一步需要较长时间)..."
echo ""
echo -e "  ${{CYAN}}────────────────────────────────────────────────────────────────${{NC}}"

if "$VENV_DIR/bin/pip" install DEPS_PLACEHOLDER 2>&1 | while IFS= read -r line; do
    if [[ "$line" == *"Downloading"* ]]; then
        # 提取文件名和大小
        echo -e "       📥 $line" | sed 's/Downloading/下载中:/'
    elif [[ "$line" == *"Installing collected"* ]]; then
        echo -e "       📦 正在安装已下载的包..."
    elif [[ "$line" == *"Successfully installed"* ]]; then
        echo -e "       ${{GREEN}}✅ 安装成功${{NC}}"
    fi
done; then
    echo ""
else
    echo ""
    echo -e "  ${{RED}}❌ 依赖安装失败${{NC}}"
    echo -e "  详细日志: $LOG_FILE"
    echo ""
    echo "  按回车键退出..."
    read
    exit 1
fi

echo -e "  ${{CYAN}}────────────────────────────────────────────────────────────────${{NC}}"
echo ""
echo -e "  ${{GREEN}}✅${{NC}} ${{BOLD}}[3/3]${{NC}} 所有依赖安装完成"
echo ""
echo -e "${{CYAN}}════════════════════════════════════════════════════════════════${{NC}}"
echo ""
echo -e "  ${{GREEN}}${{BOLD}}🎉 安装完成！正在启动引典...${{NC}}"
echo ""

sleep 1

# 启动应用
export PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True
exec "$VENV_DIR/bin/python3" "$RESOURCES/main.py"
INSTALL_SCRIPT_EOF

    # 替换依赖占位符
    sed -i '' "s/DEPS_PLACEHOLDER/{deps_str}/" "$install_script"
    chmod +x "$install_script"

    # 在终端中运行安装脚本
    osascript << EOF
tell application "Terminal"
    activate
    do script "clear && \\"$install_script\\" \\"$RESOURCES\\" \\"$python\\""
end tell
EOF
}}

# 主程序
main() {{
    cd "$RESOURCES"

    # 检查 Python
    PYTHON=$(check_python)
    if [ -z "$PYTHON" ]; then
        osascript -e 'display dialog "需要安装 Python 3.9 或更高版本\n\n请访问 https://www.python.org 下载安装" with title "引典" buttons {{"确定"}} with icon stop'
        exit 1
    fi

    # 检查是否需要安装依赖
    NEED_INSTALL=false
    if [ -f "$VENV_DIR/bin/python3" ]; then
        PYTHON="$VENV_DIR/bin/python3"
        if ! check_deps "$PYTHON"; then
            NEED_INSTALL=true
        fi
    else
        if ! check_deps "$PYTHON"; then
            NEED_INSTALL=true
        fi
    fi

    # 如果需要安装依赖，在终端中运行安装
    if [ "$NEED_INSTALL" = true ]; then
        run_install_in_terminal "$PYTHON"
        exit 0
    fi

    # 依赖已安装，直接启动应用
    if [ -f "$VENV_DIR/bin/python3" ]; then
        PYTHON="$VENV_DIR/bin/python3"
    fi

    export PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True
    exec "$PYTHON" "$RESOURCES/main.py"
}}

main "$@"
'''
    launcher_path = macos_dir / APP_NAME
    launcher_path.write_text(launcher)
    os.chmod(launcher_path, 0o755)

    print(f"✓ macOS 应用包创建完成: {app_dir}")
    print(f"  大小: {get_size_mb(str(app_dir)):.1f} MB")

    # 创建备用启动脚本（避免 Gatekeeper 问题）
    backup_launcher = f'''#!/bin/bash
# ===================================================
# 引典 (YinDian) - macOS 备用启动脚本
# 如果双击 .app 无法启动，请使用此脚本
# ===================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_PATH="$SCRIPT_DIR/{APP_NAME}.app"

if [ -d "$APP_PATH" ]; then
    # 移除隔离属性（如果存在）
    xattr -cr "$APP_PATH" 2>/dev/null
    # 启动应用
    open "$APP_PATH"
else
    echo "错误: 找不到 {APP_NAME}.app"
    echo "请确保此脚本与 {APP_NAME}.app 在同一目录"
    exit 1
fi
'''
    backup_launcher_path = dist_dir / f"启动{APP_NAME}.command"
    backup_launcher_path.write_text(backup_launcher)
    os.chmod(backup_launcher_path, 0o755)
    print(f"✓ 备用启动脚本创建完成: {backup_launcher_path}")

    return app_dir


def create_windows_package(dist_dir: Path, project_root: Path) -> Path:
    """创建 Windows 便携包"""
    print("创建 Windows 便携包...")

    win_dir = dist_dir / f"{APP_NAME}_Windows"

    # 清理旧的构建
    if win_dir.exists():
        shutil.rmtree(win_dir)

    win_dir.mkdir(parents=True, exist_ok=True)

    # 复制源代码
    copy_source_files(win_dir, project_root)

    # 复制图标
    icon_src = project_root / "icon.ico"
    if icon_src.exists():
        shutil.copy(icon_src, win_dir / "icon.ico")

    deps_str = " ".join(CORE_DEPS)

    # 创建 BAT 启动脚本
    batch = f'''@echo off
chcp 65001 >nul
title 引典 v{VERSION}
setlocal enabledelayedexpansion

:: 设置路径
set "APP_DIR=%~dp0"
set "VENV_DIR=%APP_DIR%venv"
set "LOG_FILE=%APP_DIR%install.log"

:: 检查 Python
set "PYTHON_CMD="

:: 检查虚拟环境
if exist "%VENV_DIR%\\Scripts\\python.exe" (
    set "PYTHON_CMD=%VENV_DIR%\\Scripts\\python.exe"
    goto :check_deps
)

:: 查找系统 Python
for %%P in (python3 python py) do (
    where %%P >nul 2>nul
    if !errorlevel! equ 0 (
        for /f "tokens=*" %%V in ('%%P -c "import sys; print(f'{{sys.version_info.major}}.{{sys.version_info.minor}}')" 2^>nul') do (
            for /f "tokens=1,2 delims=." %%A in ("%%V") do (
                if %%A geq 3 if %%B geq 9 (
                    set "PYTHON_CMD=%%P"
                    goto :found_python
                )
            )
        )
    )
)

echo.
echo  [错误] 需要安装 Python 3.9 或更高版本
echo.
echo  请访问 https://www.python.org 下载安装
echo  安装时请勾选 "Add Python to PATH"
echo.
pause
exit /b 1

:found_python

:check_deps
:: 检查依赖
"%PYTHON_CMD%" -c "import PyQt6, paddleocr, fitz" 2>nul
if !errorlevel! equ 0 (
    goto :run_app
)

:: 首次运行，显示安装界面
cls
echo.
echo  ╔═══════════════════════════════════════════════════════════╗
echo  ║              引典 v{VERSION} - 首次运行设置                  ║
echo  ╚═══════════════════════════════════════════════════════════╝
echo.
echo  正在安装必要的依赖组件，请勿关闭此窗口...
echo  预计需要 5-10 分钟，取决于网络速度
echo.
echo  ─────────────────────────────────────────────────────────────
echo.

:: 创建虚拟环境
if not exist "%VENV_DIR%" (
    echo  [1/3] 创建 Python 虚拟环境...
    "%PYTHON_CMD%" -m venv "%VENV_DIR%" >> "%LOG_FILE%" 2>&1
    if !errorlevel! neq 0 (
        echo  [错误] 创建虚拟环境失败
        echo  详细日志: %LOG_FILE%
        pause
        exit /b 1
    )
    echo  [OK] 虚拟环境创建完成
) else (
    echo  [OK] 虚拟环境已存在
)
echo.

set "PYTHON_CMD=%VENV_DIR%\\Scripts\\python.exe"
set "PIP_CMD=%VENV_DIR%\\Scripts\\pip.exe"

:: 升级 pip
echo  [2/3] 升级 pip...
"%PIP_CMD%" install --upgrade pip -q >> "%LOG_FILE%" 2>&1
echo  [OK] pip 升级完成
echo.

:: 安装依赖（显示实时进度）
echo  [3/3] 安装核心依赖 (这一步需要较长时间)...
echo.
"%PIP_CMD%" install {deps_str} 2>&1 | findstr /C:"Downloading" /C:"Installing" /C:"Successfully"
if !errorlevel! neq 0 (
    :: 如果 findstr 没找到匹配，再检查一次安装是否成功
    "%PYTHON_CMD%" -c "import PyQt6, paddleocr, fitz" 2>nul
    if !errorlevel! neq 0 (
        echo.
        echo  [错误] 依赖安装失败
        echo  请检查网络连接后重试
        echo  详细日志: %LOG_FILE%
        echo.
        pause
        exit /b 1
    )
)

echo.
echo  ─────────────────────────────────────────────────────────────
echo.
echo  [OK] 所有依赖安装完成！
echo.
echo  正在启动引典...
echo.

:run_app
:: 禁用 PaddlePaddle 网络检查（加快启动）
set PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True

:: 启动应用
cd /d "%APP_DIR%"
"%PYTHON_CMD%" main.py

if !errorlevel! neq 0 (
    echo.
    echo  [错误] 应用启动失败
    pause
)
'''
    (win_dir / f"启动{APP_NAME}.bat").write_text(batch, encoding='utf-8')

    # 创建 PowerShell 启动脚本（更友好的UI）
    ps_script = f'''# =====================================================
# 引典 (YinDian) - Windows PowerShell 启动脚本
# 版本: {VERSION}
# =====================================================

$ErrorActionPreference = "Stop"
$Host.UI.RawUI.WindowTitle = "引典 v{VERSION}"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvDir = Join-Path $ScriptDir "venv"
$LogFile = Join-Path $ScriptDir "install.log"

Write-Host "====================================================="
Write-Host "  引典 v{VERSION} - 古籍引文匹配软件"
Write-Host "====================================================="
Write-Host ""

# 检查 Python
function Find-Python {{
    # 检查虚拟环境
    $venvPython = Join-Path $VenvDir "Scripts\\python.exe"
    if (Test-Path $venvPython) {{
        return $venvPython
    }}

    # 查找系统 Python
    foreach ($cmd in @("python3", "python", "py")) {{
        try {{
            $pythonPath = (Get-Command $cmd -ErrorAction SilentlyContinue).Source
            if ($pythonPath) {{
                $version = & $pythonPath -c "import sys; print(f'{{sys.version_info.major}}.{{sys.version_info.minor}}')"
                $parts = $version.Split(".")
                if ([int]$parts[0] -ge 3 -and [int]$parts[1] -ge 9) {{
                    return $pythonPath
                }}
            }}
        }} catch {{}}
    }}
    return $null
}}

$Python = Find-Python
if (-not $Python) {{
    Write-Host ""
    Write-Host "[错误] 需要安装 Python 3.9 或更高版本" -ForegroundColor Red
    Write-Host ""
    Write-Host "请访问 https://www.python.org 下载安装"
    Write-Host '安装时请勾选 "Add Python to PATH"'
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}}

Write-Host "Python: $Python"
Write-Host ""

# 检查依赖
$depsInstalled = $false
try {{
    & $Python -c "import PyQt6, paddleocr, fitz" 2>$null
    $depsInstalled = $true
}} catch {{}}

if (-not $depsInstalled) {{
    Write-Host "====================================================="
    Write-Host "  首次运行，正在安装依赖..."
    Write-Host "  这可能需要 5-10 分钟，请耐心等待"
    Write-Host "====================================================="
    Write-Host ""

    # 创建虚拟环境
    if (-not (Test-Path $VenvDir)) {{
        Write-Host "[1/3] 创建虚拟环境..."
        & $Python -m venv $VenvDir 2>&1 | Out-File -Append $LogFile
    }}

    $Python = Join-Path $VenvDir "Scripts\\python.exe"
    $Pip = Join-Path $VenvDir "Scripts\\pip.exe"

    # 升级 pip
    Write-Host "[2/3] 升级 pip..."
    & $Pip install --upgrade pip 2>&1 | Out-File -Append $LogFile

    # 安装依赖
    Write-Host "[3/3] 安装核心依赖..."
    $deps = @({", ".join([f'"{d}"' for d in CORE_DEPS])})
    & $Pip install @deps 2>&1 | Out-File -Append $LogFile

    if ($LASTEXITCODE -ne 0) {{
        Write-Host ""
        Write-Host "[错误] 依赖安装失败" -ForegroundColor Red
        Write-Host "请检查网络连接后重试"
        Write-Host "详细日志: $LogFile"
        Write-Host ""
        Read-Host "按回车键退出"
        exit 1
    }}

    Write-Host ""
    Write-Host "[成功] 依赖安装完成！" -ForegroundColor Green
    Write-Host ""
}}

# 使用虚拟环境的 Python
$venvPython = Join-Path $VenvDir "Scripts\\python.exe"
if (Test-Path $venvPython) {{
    $Python = $venvPython
}}

# 禁用 PaddlePaddle 网络检查
$env:PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK = "True"

# 启动应用
Set-Location $ScriptDir
Write-Host "启动应用..."
& $Python (Join-Path $ScriptDir "main.py")
'''
    (win_dir / f"启动{APP_NAME}.ps1").write_text(ps_script, encoding='utf-8')

    print(f"✓ Windows 便携包创建完成: {win_dir}")
    print(f"  大小: {get_size_mb(str(win_dir)):.1f} MB")

    return win_dir


def create_linux_package(dist_dir: Path, project_root: Path) -> Path:
    """创建 Linux 便携包"""
    print("创建 Linux 便携包...")

    linux_dir = dist_dir / f"{APP_NAME}_Linux"

    # 清理旧的构建
    if linux_dir.exists():
        shutil.rmtree(linux_dir)

    linux_dir.mkdir(parents=True, exist_ok=True)

    # 复制源代码
    copy_source_files(linux_dir, project_root)

    deps_str = " ".join(CORE_DEPS)

    # 创建 Linux 启动脚本
    launcher = f'''#!/bin/bash
# ===================================================
# 引典 (YinDian) - Linux 启动脚本
# 版本: {VERSION}
# ===================================================

set -e

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"
LOG_FILE="$SCRIPT_DIR/install.log"

# 颜色定义
RED='\\033[0;31m'
GREEN='\\033[0;32m'
YELLOW='\\033[1;33m'
BLUE='\\033[0;34m'
NC='\\033[0m' # No Color

echo -e "${{BLUE}}====================================================="
echo "  引典 v{VERSION} - 古籍引文匹配软件"
echo -e "=====================================================${{NC}}"
echo ""

# 检测发行版和包管理器
detect_distro() {{
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        DISTRO=$ID
    elif command -v lsb_release &> /dev/null; then
        DISTRO=$(lsb_release -is | tr '[:upper:]' '[:lower:]')
    else
        DISTRO="unknown"
    fi
    echo "$DISTRO"
}}

# 显示系统依赖安装提示
show_system_deps_hint() {{
    local distro=$(detect_distro)
    echo -e "${{YELLOW}}[提示] 如果遇到 Qt6 相关错误，请先安装系统依赖:${{NC}}"
    echo ""
    case $distro in
        ubuntu|debian|linuxmint|pop)
            echo "  sudo apt update"
            echo "  sudo apt install python3-dev python3-venv libgl1 libxcb-cursor0"
            echo "  # 如需 Qt6 支持:"
            echo "  sudo apt install qt6-base-dev"
            ;;
        fedora|rhel|centos|rocky|alma)
            echo "  sudo dnf install python3-devel mesa-libGL xcb-util-cursor"
            echo "  # 如需 Qt6 支持:"
            echo "  sudo dnf install qt6-qtbase-devel"
            ;;
        arch|manjaro|endeavouros)
            echo "  sudo pacman -S python python-pip mesa libxcb"
            echo "  # 如需 Qt6 支持:"
            echo "  sudo pacman -S qt6-base"
            ;;
        opensuse*|suse*)
            echo "  sudo zypper install python3-devel Mesa-libGL1 libxcb-cursor0"
            ;;
        *)
            echo "  请安装以下依赖: Python 3.9+, OpenGL, xcb-cursor"
            ;;
    esac
    echo ""
}}

# 检查 Python 版本
check_python() {{
    local python_cmd=""

    # 优先使用 venv 中的 Python
    if [ -f "$VENV_DIR/bin/python3" ]; then
        echo "$VENV_DIR/bin/python3"
        return 0
    fi

    # 查找系统 Python
    for cmd in python3.12 python3.11 python3.10 python3.9 python3; do
        if command -v $cmd &> /dev/null; then
            # 检查版本
            version=$($cmd -c "import sys; print(f'{{sys.version_info.major}}.{{sys.version_info.minor}}')" 2>/dev/null)
            major=$(echo $version | cut -d. -f1)
            minor=$(echo $version | cut -d. -f2)
            if [ "$major" -ge 3 ] && [ "$minor" -ge 9 ]; then
                echo $(command -v $cmd)
                return 0
            fi
        fi
    done

    return 1
}}

# 检查依赖是否已安装
check_deps() {{
    local python="$1"
    "$python" -c "import PyQt6, paddleocr, fitz" 2>/dev/null
    return $?
}}

# 安装依赖
install_deps() {{
    local python="$1"

    echo -e "${{YELLOW}}====================================================="
    echo "  首次运行，正在安装依赖..."
    echo "  这可能需要 5-10 分钟，请耐心等待"
    echo -e "=====================================================${{NC}}"
    echo ""

    # 显示系统依赖提示
    show_system_deps_hint

    # 创建虚拟环境
    if [ ! -d "$VENV_DIR" ]; then
        echo -e "${{BLUE}}[1/3] 创建虚拟环境...${{NC}}"
        "$python" -m venv "$VENV_DIR" >> "$LOG_FILE" 2>&1
        if [ $? -ne 0 ]; then
            echo -e "${{RED}}[错误] 创建虚拟环境失败${{NC}}"
            echo "可能需要安装 python3-venv: sudo apt install python3-venv"
            echo "详细日志: $LOG_FILE"
            exit 1
        fi
    fi

    # 升级 pip
    echo -e "${{BLUE}}[2/3] 升级 pip...${{NC}}"
    "$VENV_DIR/bin/pip" install --upgrade pip >> "$LOG_FILE" 2>&1

    # 安装依赖
    echo -e "${{BLUE}}[3/3] 安装核心依赖...${{NC}}"
    if ! "$VENV_DIR/bin/pip" install {deps_str} >> "$LOG_FILE" 2>&1; then
        echo -e "${{RED}}[错误] 依赖安装失败${{NC}}"
        echo "请检查网络连接后重试"
        echo "详细日志: $LOG_FILE"
        exit 1
    fi

    echo ""
    echo -e "${{GREEN}}[成功] 依赖安装完成！${{NC}}"
    echo ""
    return 0
}}

# 主程序
main() {{
    cd "$SCRIPT_DIR"

    # 检查 Python
    echo "检查 Python 环境..."
    PYTHON=$(check_python)
    if [ -z "$PYTHON" ]; then
        echo -e "${{RED}}[错误] 需要安装 Python 3.9 或更高版本${{NC}}"
        echo ""
        local distro=$(detect_distro)
        case $distro in
            ubuntu|debian|linuxmint|pop)
                echo "安装 Python: sudo apt install python3 python3-pip python3-venv"
                ;;
            fedora|rhel|centos)
                echo "安装 Python: sudo dnf install python3 python3-pip"
                ;;
            arch|manjaro)
                echo "安装 Python: sudo pacman -S python python-pip"
                ;;
            *)
                echo "请访问 https://www.python.org 下载安装 Python 3.9+"
                ;;
        esac
        exit 1
    fi
    echo "Python: $PYTHON"
    echo ""

    # 检查依赖
    if [ -f "$VENV_DIR/bin/python3" ]; then
        PYTHON="$VENV_DIR/bin/python3"
        if ! check_deps "$PYTHON"; then
            install_deps "$PYTHON"
        fi
    else
        if ! check_deps "$PYTHON"; then
            install_deps "$PYTHON"
            PYTHON="$VENV_DIR/bin/python3"
        fi
    fi

    # 如果有venv，优先使用
    if [ -f "$VENV_DIR/bin/python3" ]; then
        PYTHON="$VENV_DIR/bin/python3"
    fi

    # 禁用 PaddlePaddle 网络检查（加快启动）
    export PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True

    # 设置 Qt 平台插件（解决某些 Linux 环境的显示问题）
    export QT_QPA_PLATFORM="${{QT_QPA_PLATFORM:-xcb}}"

    echo "启动应用..."
    exec "$PYTHON" "$SCRIPT_DIR/main.py"
}}

main "$@"
'''
    launcher_path = linux_dir / f"启动{APP_NAME}.sh"
    launcher_path.write_text(launcher)
    os.chmod(launcher_path, 0o755)

    # 创建桌面文件（.desktop）
    desktop_file = f'''[Desktop Entry]
Name=引典
Name[en]=YinDian
Comment=古籍引文匹配软件
Comment[en]=Ancient Chinese Citation Matching Software
Exec=bash -c "cd $(dirname %k) && ./启动引典.sh"
Icon=icon
Terminal=false
Type=Application
Categories=Office;Education;
StartupNotify=true
'''
    (linux_dir / f"{APP_NAME}.desktop").write_text(desktop_file)
    os.chmod(linux_dir / f"{APP_NAME}.desktop", 0o755)

    print(f"✓ Linux 便携包创建完成: {linux_dir}")
    print(f"  大小: {get_size_mb(str(linux_dir)):.1f} MB")

    return linux_dir


def create_readme(dist_dir: Path):
    """创建统一的 README 文件"""
    readme = f'''# 引典 (YinDian) v{VERSION}

古籍引文匹配软件 - Ancient Chinese Citation Matching Software

## 系统要求

| 平台 | 最低要求 |
|------|----------|
| macOS | 10.15+ (Catalina), Python 3.9+ |
| Windows | Windows 10+, Python 3.9+ |
| Linux | Ubuntu 20.04+/Fedora 33+, Python 3.9+ |

**共同要求:**
- 网络连接（首次运行时需要下载依赖）
- 约 2GB 磁盘空间（用于依赖安装）

## 使用说明

### macOS
1. 解压 `{APP_NAME}_v{VERSION}_macOS.zip`
2. 双击 `{APP_NAME}.app` 运行
3. 首次运行会自动安装依赖（约 5-10 分钟）

**注意:** 首次打开可能提示"无法验证开发者"，请右键点击 → 打开 → 打开

### Windows
1. 解压 `{APP_NAME}_v{VERSION}_Windows.zip`
2. 双击 `启动{APP_NAME}.bat` 运行
3. 首次运行会自动安装依赖（约 5-10 分钟）

**注意:**
- 请确保已安装 Python 3.9+，并在安装时勾选 "Add Python to PATH"
- 下载 Python: https://www.python.org/downloads/

### Linux
1. 解压 `{APP_NAME}_v{VERSION}_Linux.tar.gz`
   ```
   tar -xzf {APP_NAME}_v{VERSION}_Linux.tar.gz
   ```
2. 运行启动脚本
   ```
   cd {APP_NAME}_Linux
   ./启动{APP_NAME}.sh
   ```
3. 首次运行会自动安装依赖（约 5-10 分钟）

**注意:** 可能需要先安装系统依赖:

Ubuntu/Debian:
```
sudo apt update
sudo apt install python3-dev python3-venv libgl1 libxcb-cursor0
```

Fedora/RHEL:
```
sudo dnf install python3-devel mesa-libGL xcb-util-cursor
```

Arch Linux:
```
sudo pacman -S python python-pip mesa libxcb
```

## 常见问题

### Q: 安装依赖时卡住或失败怎么办？
A: 检查网络连接，使用稳定的网络环境。可以查看安装日志文件 `install.log` 了解详情。

### Q: macOS 提示"无法验证开发者"？
A: 右键点击应用 → 打开 → 在弹出对话框中点击"打开"

### Q: Windows 提示"Windows 保护了你的电脑"？
A: 点击"更多信息" → "仍要运行"

### Q: Linux 下 Qt 显示问题？
A: 尝试安装 Qt6 开发库，或设置环境变量:
```
export QT_QPA_PLATFORM=xcb
```

## 技术支持

如有问题，请联系开发者或提交 Issue。

---
© {datetime.now().year} 引典开发团队
'''
    (dist_dir / "README.txt").write_text(readme, encoding='utf-8')
    print(f"✓ README 创建完成: {dist_dir}/README.txt")


def create_zip(source_dir: Path, output_name: str) -> Path:
    """创建 ZIP 包"""
    dist_dir = source_dir.parent
    zip_path = dist_dir / output_name

    # 删除旧的zip
    if zip_path.exists():
        zip_path.unlink()

    print(f"创建压缩包: {output_name}...")
    shutil.make_archive(
        str(zip_path.with_suffix('')),
        'zip',
        source_dir.parent,
        source_dir.name
    )

    print(f"✓ ZIP 包创建完成: {zip_path}")
    print(f"  大小: {get_size_mb(str(zip_path)):.1f} MB")

    return zip_path


def create_tarball(source_dir: Path, output_name: str) -> Path:
    """创建 tar.gz 包"""
    dist_dir = source_dir.parent
    tarball_path = dist_dir / output_name

    # 删除旧的tarball
    if tarball_path.exists():
        tarball_path.unlink()

    print(f"创建压缩包: {output_name}...")
    with tarfile.open(tarball_path, "w:gz") as tar:
        tar.add(source_dir, arcname=source_dir.name)

    print(f"✓ tar.gz 包创建完成: {tarball_path}")
    print(f"  大小: {get_size_mb(str(tarball_path)):.1f} MB")

    return tarball_path


def main():
    print("=" * 60)
    print(f"  引典 v{VERSION} 跨平台分发包创建工具")
    print("=" * 60)
    print()

    project_root = get_project_root()
    dist_dir = project_root / "dist"
    dist_dir.mkdir(exist_ok=True)

    # 询问要创建哪些平台的包
    print("选择要创建的分发包:")
    print("  1. 仅当前平台")
    print("  2. 所有平台 (macOS, Windows, Linux)")
    print()

    choice = input("请选择 [1/2，默认为2]: ").strip() or "2"
    print()

    current_platform = platform.system()
    create_all = (choice == "2")

    created_packages = []

    # macOS
    if create_all or current_platform == "Darwin":
        print("-" * 60)
        app_dir = create_macos_app(dist_dir, project_root)
        # 创建临时目录包含 .app 和启动脚本
        macos_pkg_dir = dist_dir / f"{APP_NAME}_macOS"
        if macos_pkg_dir.exists():
            shutil.rmtree(macos_pkg_dir)
        macos_pkg_dir.mkdir()
        # 复制 .app 和启动脚本到临时目录
        shutil.copytree(app_dir, macos_pkg_dir / f"{APP_NAME}.app")
        backup_script = dist_dir / f"启动{APP_NAME}.command"
        if backup_script.exists():
            shutil.copy(backup_script, macos_pkg_dir / f"启动{APP_NAME}.command")
            os.chmod(macos_pkg_dir / f"启动{APP_NAME}.command", 0o755)
        # 打包
        zip_path = create_zip(macos_pkg_dir, f"yindian_v{VERSION}_macOS.zip")
        created_packages.append(("macOS", zip_path))
        print()

    # Windows
    if create_all or current_platform == "Windows":
        print("-" * 60)
        win_dir = create_windows_package(dist_dir, project_root)
        zip_path = create_zip(win_dir, f"yindian_v{VERSION}_Windows.zip")
        created_packages.append(("Windows", zip_path))
        print()

    # Linux
    if create_all or current_platform == "Linux":
        print("-" * 60)
        linux_dir = create_linux_package(dist_dir, project_root)
        tarball_path = create_tarball(linux_dir, f"yindian_v{VERSION}_Linux.tar.gz")
        created_packages.append(("Linux", tarball_path))
        print()

    # 创建 README
    print("-" * 60)
    create_readme(dist_dir)
    print()

    # 打印摘要
    print("=" * 60)
    print("  分发包创建完成！")
    print("=" * 60)
    print()
    print("生成的文件:")
    for platform_name, pkg_path in created_packages:
        size = get_size_mb(str(pkg_path))
        print(f"  - {pkg_path.name} ({platform_name}, {size:.1f} MB)")
    print(f"  - README.txt (使用说明)")
    print()
    print(f"输出目录: {dist_dir}")
    print()
    print("分发步骤:")
    print("  1. 将对应平台的压缩包发送给用户")
    print("  2. 用户解压后按 README.txt 说明运行")
    print("  3. 首次运行时自动安装依赖（需要网络）")


if __name__ == "__main__":
    main()
