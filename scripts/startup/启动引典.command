#!/bin/bash
# 引典 - 古籍引文匹配软件 启动脚本
# 双击此文件即可启动软件

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "======================================"
    echo "  首次运行，需要安装依赖"
    echo "======================================"
    echo ""
    echo "检测到这是首次运行，需要先安装软件依赖。"
    echo ""
    read -p "是否现在安装? (y/n): " answer
    if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
        bash "$SCRIPT_DIR/setup.command"
        if [ $? -ne 0 ]; then
            echo "安装失败，请检查错误信息"
            read -p "按回车键退出..."
            exit 1
        fi
    else
        echo "请先运行 setup.command 安装依赖"
        read -p "按回车键退出..."
        exit 1
    fi
fi

# 激活虚拟环境
source venv/bin/activate

# 启动软件
echo "正在启动引典..."
python main.py

# 如果出错，保持窗口打开
if [ $? -ne 0 ]; then
    echo ""
    echo "启动失败，请检查错误信息"
    echo "按任意键关闭..."
    read -n 1
fi
