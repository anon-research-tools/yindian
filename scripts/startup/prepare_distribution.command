#!/bin/bash
# 准备分发包脚本

echo "======================================"
echo "  引典 - 分发包准备工具"
echo "======================================"
echo ""

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 获取上级目录
PARENT_DIR="$(dirname "$SCRIPT_DIR")"
DIST_DIR="$PARENT_DIR/引典软件_分发版"

echo "选择分发方式："
echo ""
echo "  1. 精简版 (约 50MB) - 不含依赖，用户需运行 setup 安装"
echo "  2. 完整版 (约 1GB+) - 包含所有依赖，可直接使用"
echo ""
read -p "请选择 (1/2): " choice

# 清理目标目录
rm -rf "$DIST_DIR"
mkdir -p "$DIST_DIR"

echo ""
echo "正在准备分发包..."

# 复制核心文件
cp -r core export models ui data static templates "$DIST_DIR/"
cp main.py requirements.txt 使用说明.txt "$DIST_DIR/"
cp 启动引典.command 启动引典.bat "$DIST_DIR/"
cp setup.command setup.bat "$DIST_DIR/"
cp 启动引典Web版.command web_app.py "$DIST_DIR/" 2>/dev/null

# 设置可执行权限
chmod +x "$DIST_DIR/"*.command

if [ "$choice" = "2" ]; then
    echo "正在复制虚拟环境 (这可能需要几分钟)..."
    cp -r venv "$DIST_DIR/"
fi

# 清理缓存文件
find "$DIST_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null
find "$DIST_DIR" -name "*.pyc" -delete 2>/dev/null
find "$DIST_DIR" -name ".DS_Store" -delete 2>/dev/null

# 显示结果
echo ""
echo "======================================"
DIST_SIZE=$(du -sh "$DIST_DIR" | cut -f1)
echo "  分发包已准备完成！"
echo "  位置: $DIST_DIR"
echo "  大小: $DIST_SIZE"
echo "======================================"
echo ""

if [ "$choice" = "1" ]; then
    echo "提示: 精简版需要用户首次运行 setup 安装依赖"
else
    echo "提示: 完整版可直接双击启动引典运行"
fi

echo ""
read -p "按回车键退出..."
