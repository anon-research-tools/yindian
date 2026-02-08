@echo off
chcp 65001 >nul
title 引典 - 古籍引文匹配软件

cd /d "%~dp0"

:: 检查虚拟环境是否存在
if not exist "venv" (
    echo ======================================
    echo   首次运行，需要安装依赖
    echo ======================================
    echo.
    echo 检测到这是首次运行，需要先安装软件依赖。
    echo.
    set /p answer="是否现在安装? (y/n): "
    if /i "%answer%"=="y" (
        call setup.bat
        if errorlevel 1 (
            echo 安装失败，请检查错误信息
            pause
            exit /b 1
        )
    ) else (
        echo 请先运行 setup.bat 安装依赖
        pause
        exit /b 1
    )
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 启动软件
echo 正在启动引典...
python main.py

if errorlevel 1 (
    echo.
    echo 启动失败，请检查错误信息
    pause
)
