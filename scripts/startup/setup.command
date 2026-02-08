#!/bin/bash
# 引典 - 首次安装脚本 (Mac)
# 双击运行此脚本安装所有依赖

echo "======================================"
echo "  引典 - 古籍引文匹配软件 安装程序"
echo "======================================"
echo ""

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 检查 Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python 3"
    echo "请先安装 Python 3: https://www.python.org/downloads/"
    echo ""
    read -p "按回车键退出..."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1)
echo "✓ 检测到 $PYTHON_VERSION"

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo ""
    echo "正在创建虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ 创建虚拟环境失败"
        read -p "按回车键退出..."
        exit 1
    fi
    echo "✓ 虚拟环境创建成功"
else
    echo "✓ 虚拟环境已存在"
fi

# 激活虚拟环境
source venv/bin/activate

# 升级 pip
echo ""
echo "正在升级 pip..."
pip install --upgrade pip -q

# 安装依赖
echo ""
echo "正在安装依赖包 (这可能需要几分钟)..."
echo ""

pip install PyQt6 PyMuPDF Whoosh openpyxl python-docx Pillow tqdm paddlepaddle paddleocr

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ 依赖安装失败"
    read -p "按回车键退出..."
    exit 1
fi

echo ""
echo "======================================"
echo "  ✓ 安装完成!"
echo "======================================"
echo ""
echo "现在可以双击 '启动引典.command' 来运行软件"
echo ""
read -p "按回车键退出..."
