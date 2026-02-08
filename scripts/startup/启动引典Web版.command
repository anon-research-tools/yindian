#!/bin/bash
# 引典 - 古籍引文匹配系統 Web 版啟動腳本

# 切換到腳本所在目錄
cd "$(dirname "$0")"

echo "=================================="
echo "引典 - 古籍引文匹配系統"
echo "Web 版本 v2.0"
echo "=================================="
echo ""

# 檢查 Python
if ! command -v python3 &> /dev/null; then
    echo "錯誤: 未找到 Python3，請先安裝 Python"
    read -p "按 Enter 鍵退出..."
    exit 1
fi

# 檢查 Flask
python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "正在安裝 Flask..."
    pip3 install flask
fi

echo "正在啟動 Web 服務器..."
echo ""
echo "請在瀏覽器中訪問: http://127.0.0.1:8080"
echo ""
echo "按 Ctrl+C 停止服務器"
echo ""

# 啟動 Flask 應用
python3 web_app.py
