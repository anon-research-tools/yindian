@echo off
chcp 65001 >nul
title 引典 - 安装程序

echo ======================================
echo   引典 - 古籍引文匹配软件 安装程序
echo ======================================
echo.

cd /d "%~dp0"

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo × 错误: 未找到 Python
    echo 请先安装 Python 3: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo √ 检测到 %PYTHON_VER%

:: 创建虚拟环境
if not exist "venv" (
    echo.
    echo 正在创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo × 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo √ 虚拟环境创建成功
) else (
    echo √ 虚拟环境已存在
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 升级 pip
echo.
echo 正在升级 pip...
python -m pip install --upgrade pip -q

:: 安装依赖
echo.
echo 正在安装依赖包 (这可能需要几分钟)...
echo.

pip install PyQt6 PyMuPDF Whoosh openpyxl python-docx Pillow tqdm paddlepaddle paddleocr

if errorlevel 1 (
    echo.
    echo × 依赖安装失败
    pause
    exit /b 1
)

echo.
echo ======================================
echo   √ 安装完成!
echo ======================================
echo.
echo 现在可以双击 '启动引典.bat' 来运行软件
echo.
pause
