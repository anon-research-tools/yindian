#!/usr/bin/env python3
"""
测试 v2 界面组件
不依赖完整项目，只测试界面布局
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel
    from PyQt6.QtCore import Qt
    from ui.components.navigation_rail import NavigationRail
    from ui.styles import fonts
    from ui.styles.theme_manager import ThemeManager

    print("✓ 所有导入成功")

    # 创建应用
    app = QApplication(sys.argv)

    # 设置字体
    fonts.setup_application_fonts(app)

    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle("引典 v2 - 测试")
    window.setMinimumSize(1440, 900)

    # 中央容器
    central = QWidget()
    theme = ThemeManager()
    central.setStyleSheet(f"background-color: {theme.get_color('bg-main')};")
    window.setCentralWidget(central)

    # 主布局
    main_layout = QHBoxLayout(central)
    main_layout.setContentsMargins(0, 0, 0, 0)
    main_layout.setSpacing(0)

    # 导航栏
    nav_rail = NavigationRail()
    main_layout.addWidget(nav_rail)

    # 内容区域
    content = QWidget()
    content.setStyleSheet("background: transparent;")
    content_layout = QVBoxLayout(content)
    content_layout.setContentsMargins(48, 64, 48, 64)

    title = QLabel("引典 v2 - Japanese-Swiss 风格")
    title.setFont(fonts.font_title())
    title.setStyleSheet("color: #000000;")
    title.setAlignment(Qt.AlignmentFlag.AlignCenter)
    content_layout.addWidget(title)

    subtitle = QLabel("基础框架测试成功 ✓")
    subtitle.setFont(fonts.font_subtitle())
    subtitle.setStyleSheet("color: #666666;")
    subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
    content_layout.addWidget(subtitle)

    content_layout.addStretch()

    main_layout.addWidget(content, 1)

    # 显示窗口
    window.show()

    print("✓ 界面显示成功")
    print("提示: 可以点击左侧导航栏按钮测试交互")

    sys.exit(app.exec())

except ImportError as e:
    print(f"✗ 导入失败: {e}")
    print("请确保已安装 PyQt6:")
    print("  pip install PyQt6")
    sys.exit(1)
except Exception as e:
    print(f"✗ 运行失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
