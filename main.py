#!/usr/bin/env python3
"""
引典 - 古籍引文匹配软件
主程序入口

功能：
- 上传PDF -> OCR识别 -> 文本匹配 -> 生成报告
- 面向图书馆/档案馆工作人员的傻瓜式操作

作者：引典开发团队
"""
import sys
import os

# 禁用 PaddlePaddle 启动时的网络检查（加快启动速度）
os.environ.setdefault("PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK", "True")

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Initialize logging system first
from core.logging_config import init_default_logging, get_logger
init_default_logging()
logger = get_logger("main")

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QLocale
from PyQt6.QtGui import QFont

# Import the unified main window
from ui.main_window import MainWindow


def setup_high_dpi():
    """配置高DPI支持"""
    # PyQt6 默认启用高DPI支持
    pass


def setup_font():
    """配置默认字体 - macOS native style"""
    font = QFont()
    font.setFamilies(["SF Pro Text", "PingFang SC", "-apple-system", "system-ui"])
    font.setPointSize(16)
    font.setWeight(QFont.Weight.Normal)
    QApplication.setFont(font)


def main():
    """主函数"""
    logger.info("引典 - 古籍引文匹配系统 启动中...")

    # 配置高DPI
    setup_high_dpi()

    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName("引典")
    app.setApplicationDisplayName("引典 - 古籍引文匹配系统")
    app.setOrganizationName("引典开发团队")
    app.setOrganizationDomain("yindian.app")

    # 设置中文环境
    QLocale.setDefault(QLocale(QLocale.Language.Chinese, QLocale.Country.China))

    # 配置字体
    setup_font()

    # 创建主窗口
    window = MainWindow()
    window.show()

    logger.info("使用 macOS 原生风格界面")

    # 运行事件循环
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
