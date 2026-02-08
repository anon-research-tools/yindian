#!/usr/bin/env python3
"""
引典 v2.0 - UI 優化測試腳本
驗證所有前端優化是否生效
"""
import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QFrame, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor

# 導入我們的模塊
from ui.styles.theme_manager import ThemeManager
from ui.styles import fonts
from ui.components.navigation_rail import NavigationRail
from ui.components.upload_card import UploadCard
from ui.strings import get_string as _


class OptimizationTest(QWidget):
    def __init__(self):
        super().__init__()
        self.theme = ThemeManager()
        self.setWindowTitle("引典 v2.0 - UI 優化測試")
        self.setMinimumSize(900, 700)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 左側導航欄（測試 Phase 4）
        self.nav = NavigationRail()
        layout.addWidget(self.nav)
        
        # 右側內容區
        content = QWidget()
        content.setStyleSheet(f"background-color: {self.theme.get_color('bg-main')};")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(48, 32, 48, 32)
        content_layout.setSpacing(24)
        
        # 標題區域（測試 Phase 2）
        title_label = QLabel("UI 優化測試面板")
        title_label.setFont(fonts.font_display())
        title_label.setStyleSheet(f"color: {self.theme.get_color('text-primary')};")
        content_layout.addWidget(title_label)
        
        subtitle = QLabel("檢查以下優化是否生效")
        subtitle.setFont(fonts.font_body_large())
        subtitle.setStyleSheet(f"color: {self.theme.get_color('text-secondary')};")
        content_layout.addWidget(subtitle)
        
        # 測試項目列表
        self.add_test_section(content_layout, "1. 顏色系統 (Phase 1)", [
            f"背景色: {self.theme.get_color('bg-main')} (應為 #F8F9FA 暖灰色)",
            f"主色調: {self.theme.get_color('accent-primary')} (應為 #DC2626 紅色)",
            f"成功色: {self.theme.get_color('success')} (應為 #22C55E 綠色)",
            f"文字色: {self.theme.get_color('text-primary')} (應為 #212529 深灰)",
        ])
        
        self.add_test_section(content_layout, "2. 字體層次 (Phase 2)", [
            f"Display: {fonts.FONT_SIZES['display']}px (頁面標題)",
            f"Title: {fonts.FONT_SIZES['subtitle']}px (區塊標題)",
            f"Body Large: {fonts.FONT_SIZES['body-large']}px (大正文)",
            f"Body: {fonts.FONT_SIZES['body']}px (標準正文)",
        ])
        
        # 上傳卡片測試（Phase 3 & 6）
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(32)
        
        # 左側卡片
        card1 = QFrame()
        card1.setStyleSheet(f"""
            QFrame {{
                background-color: {self.theme.get_color('bg-card')};
                border: 1px solid {self.theme.get_color('border-default')};
                border-radius: 8px;
                padding: 24px;
            }}
        """)
        card1_layout = QVBoxLayout(card1)
        
        card_title = QLabel("卡片圓角測試")
        card_title.setFont(fonts.font_title())
        card1_layout.addWidget(card_title)
        
        card_desc = QLabel("這個卡片應該有 8px 圓角\n和陰影效果")
        card_desc.setFont(fonts.font_body())
        card_desc.setStyleSheet(f"color: {self.theme.get_color('text-secondary')};")
        card1_layout.addWidget(card_desc)
        
        # 添加陰影效果
        shadow = QGraphicsDropShadowEffect(card1)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        card1.setGraphicsEffect(shadow)
        
        cards_layout.addWidget(card1)
        
        # 右側卡片（懸停效果測試）
        card2 = QPushButton("懸停效果測試\n\n鼠標移到這裡")
        card2.setFont(fonts.font_label())
        card2.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.theme.get_color('bg-card')};
                border: 2px dashed {self.theme.get_color('border-default')};
                border-radius: 8px;
                padding: 24px;
                color: {self.theme.get_color('text-primary')};
                text-align: center;
            }}
            QPushButton:hover {{
                background-color: {self.theme.get_color('primary-50')};
                border-color: {self.theme.get_color('accent-primary')};
                border-style: solid;
            }}
        """)
        card2.setMinimumHeight(150)
        cards_layout.addWidget(card2)
        
        content_layout.addLayout(cards_layout)
        
        # 測試說明
        instructions = QLabel("""
<b>檢查要點：</b><br>
1. <b>導航欄</b>：點擊「歷史」或「設置」，查看左側是否出現紅色邊框<br>
2. <b>卡片圓角</b>：上面的卡片應該是圓角，不是直角<br>
3. <b>懸停效果</b>：鼠標移到右側虛線框上，查看顏色和邊框變化<br>
4. <b>陰影效果</b>：左側卡片應該有輕微的陰影<br>
        """)
        instructions.setWordWrap(True)
        instructions.setFont(fonts.font_body())
        instructions.setStyleSheet(f"color: {self.theme.get_color('text-secondary')};")
        content_layout.addWidget(instructions)
        
        # 狀態標籤
        self.status_label = QLabel("請按照上述檢查要點測試...")
        self.status_label.setFont(fonts.font_caption())
        self.status_label.setStyleSheet(f"""
            color: {self.theme.get_color('info')};
            background-color: {self.theme.get_color('info-50')};
            padding: 12px;
            border-radius: 6px;
        """)
        content_layout.addWidget(self.status_label)
        
        # 退出按鈕
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        quit_btn = QPushButton("測試完成，退出")
        quit_btn.setFont(fonts.font_label())
        quit_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.theme.get_color('accent-primary')};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px 24px;
            }}
            QPushButton:hover {{
                background-color: {self.theme.get_color('accent-primary-hover')};
            }}
        """)
        quit_btn.clicked.connect(self.close)
        btn_layout.addWidget(quit_btn)
        
        content_layout.addLayout(btn_layout)
        content_layout.addStretch()
        
        layout.addWidget(content, 1)
        
        # 連接導航欄信號
        self.nav.page_changed.connect(self.on_nav_changed)
        
    def add_test_section(self, parent_layout, title, items):
        """添加測試區塊"""
        section = QLabel(f"<b>{title}</b><br>" + "<br>".join(f"• {item}" for item in items))
        section.setFont(fonts.font_body())
        section.setWordWrap(True)
        section.setStyleSheet(f"""
            color: {self.theme.get_color('text-primary')};
            background-color: {self.theme.get_color('bg-card')};
            padding: 16px;
            border-radius: 8px;
            border: 1px solid {self.theme.get_color('border-light')};
        """)
        parent_layout.addWidget(section)
        
    def on_nav_changed(self, page):
        """處理導航切換"""
        self.status_label.setText(f"切換到頁面: {page} - 檢查左側按鈕是否有紅色邊框指示器")


def main():
    print("=" * 60)
    print("引典 v2.0 - UI 優化測試")
    print("=" * 60)
    print()
    print("這個測試將驗證以下優化：")
    print("1. 顏色系統升級")
    print("2. 字體層次優化")
    print("3. 卡片圓角和陰影")
    print("4. 導航欄活躍指示器")
    print("5. 懸停交互效果")
    print()
    print("請觀察界面並對照檢查要點")
    print("=" * 60)
    
    app = QApplication(sys.argv)
    
    # 設置應用字體
    fonts.setup_application_fonts(app)
    
    window = OptimizationTest()
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
