#!/bin/bash
# 引典 v2.0 - Japanese-Swiss 风格启动脚本
# 双击此文件即可启动程序

# 获取脚本所在目录
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# 设置使用 v2 界面
export YINDIAN_UI_VERSION=v2

# 启动程序
echo "正在启动引典 v2.0 - Japanese-Swiss 风格..."
echo "窗口即将打开..."
python3 main.py

# 保持窗口打开以显示错误信息（如果有）
if [ $? -ne 0 ]; then
    echo ""
    echo "程序异常退出。按任意键关闭..."
    read -n 1
fi
