"""
设置对话框 - 标签页版本
提供OCR引擎选择和API配置，使用标签页分组优化用户体验
"""
import os
import json
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QRadioButton, QButtonGroup, QPushButton, QGroupBox,
    QMessageBox, QFrame, QSpinBox, QCheckBox, QSlider,
    QDoubleSpinBox, QComboBox, QTabWidget, QWidget,
    QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSignal
from PyQt6.QtGui import QFont

from core.logging_config import get_logger
from ui.strings import get_string as _

logger = get_logger("settings_dialog")


# 全局设置文件路径
SETTINGS_FILE = os.path.expanduser("~/.yindian_settings.json")


def load_settings() -> dict:
    """加载全局设置"""
    default = {
        "ocr_engine": "paddle",  # 默认使用PaddleOCR
        "gemini_api_key": "",
        "ocr_workers": min(os.cpu_count() or 2, 4),  # 默认并行进程数
        "theme": "light",  # 默认使用浅色主题
        # 图像预处理设置
        "preprocess_enabled": False,
        "preprocess_denoise": True,
        "preprocess_binarize": True,
        "preprocess_deskew": False,
        # 匹配阈值设置
        "high_threshold": 0.9,
        "medium_threshold": 0.6,
        "low_threshold": 0.35,
        # 默认导出格式
        "default_export_format": "html",
    }

    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                saved = json.load(f)
                default.update(saved)
        except Exception:
            pass

    return default


def save_settings(settings: dict):
    """保存全局设置"""
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"保存设置失败: {e}")


class ApiKeyInput(QWidget):
    """
    增强的 API 密钥输入组件
    
    功能:
    - 显示/隐藏切换
    - 复制按钮
    - 测试连接按钮
    """
    
    test_requested = pyqtSignal(str)  # 测试连接请求信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        
    def _init_ui(self):
        """初始化UI - 匹配 Pencil 设计"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # API Key 输入框 (Pencil: height 40px, padding 14px, 1px border)
        self.input = QLineEdit()
        self.input.setPlaceholderText("输入 Gemini API Key...")
        self.input.setEchoMode(QLineEdit.EchoMode.Password)
        self.input.setFixedHeight(40)
        self.input.setStyleSheet("""
            QLineEdit {
                border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px;
                padding: 0 14px; font-size: 13px; color: #1D1D1F;
            }
            QLineEdit:focus { border-color: #3B82F6; }
            QLineEdit::placeholder { color: #AEAEB2; }
        """)
        self.input.setAccessibleName("Gemini API密钥输入框")
        layout.addWidget(self.input)

        # 测试连接按钮 (Pencil: height 40px, padding 16px, 1px border)
        self.test_btn = QPushButton("测试连接")
        self.test_btn.setFixedHeight(40)
        self.test_btn.setStyleSheet("""
            QPushButton {
                background: #FFFFFF; color: #1D1D1F;
                border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px;
                padding: 0 16px;
                font-family: 'Space Grotesk', 'Inter Variable', sans-serif;
                font-size: 12px; font-weight: 500;
            }
            QPushButton:hover { background: rgba(0, 0, 0, 0.03); border-color: #3B82F6; }
        """)
        self.test_btn.setToolTip("测试API连接")
        self.test_btn.clicked.connect(self._test_connection)
        layout.addWidget(self.test_btn)

        # 隐藏的辅助按钮（保留功能但不显示，保持界面简洁）
        self.toggle_btn = QPushButton()
        self.toggle_btn.hide()
        self.copy_btn = QPushButton()
        self.copy_btn.hide()
        
    def _toggle_visibility(self):
        """切换密钥显示/隐藏"""
        if self.input.echoMode() == QLineEdit.EchoMode.Password:
            self.input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_btn.setText("🙈")
            self.toggle_btn.setToolTip("隐藏密钥")
        else:
            self.input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_btn.setText("👁")
            self.toggle_btn.setToolTip("显示密钥")
            
    def _copy_to_clipboard(self):
        """复制密钥到剪贴板"""
        from PyQt6.QtWidgets import QApplication
        QApplication.clipboard().setText(self.input.text())
        self.copy_btn.setText("✓")
        QTimer.singleShot(1000, lambda: self.copy_btn.setText("📋"))
        
    def _test_connection(self):
        """测试API连接"""
        api_key = self.input.text().strip()
        if not api_key:
            QMessageBox.warning(self, "提示", "请先输入API密钥")
            return
        self.test_requested.emit(api_key)
        
    def text(self) -> str:
        """获取输入的文本"""
        return self.input.text()
        
    def setText(self, text: str):
        """设置输入文本"""
        self.input.setText(text)
        
    def setEnabled(self, enabled: bool):
        """设置启用状态"""
        super().setEnabled(enabled)
        self.input.setEnabled(enabled)
        self.toggle_btn.setEnabled(enabled)
        self.copy_btn.setEnabled(enabled)
        self.test_btn.setEnabled(enabled)


class TestApiThread(QThread):
    """测试API连接的线程"""
    finished = pyqtSignal(bool, str)  # 成功/失败, 消息
    
    def __init__(self, api_key: str):
        super().__init__()
        self.api_key = api_key
        
    def run(self):
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            # 尝试列出模型来验证连接
            models = list(client.list_models())
            if models:
                self.finished.emit(True, f"连接成功！找到 {len(models)} 个可用模型")
            else:
                self.finished.emit(False, "连接失败：未找到可用模型")
        except Exception as e:
            self.finished.emit(False, f"连接失败: {str(e)}")


class SettingsDialog(QDialog):
    """设置对话框 - 标签页版本"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_('nav_settings'))
        self.setMinimumSize(700, 650)
        self.resize(700, 700)
        # 全局樣式：移除 QLabel 和容器的多餘邊框
        self.setStyleSheet("""
            SettingsDialog QLabel { border: none; background: transparent; }
            SettingsDialog QCheckBox { border: none; }
            SettingsDialog QRadioButton { border: none; }
        """)
        self.settings = load_settings()
        self._test_thread = None
        self._init_ui()
        self._load_values()

    def _init_ui(self):
        """初始化界面 - 使用标签页分组"""
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # === 对话框标题栏 ===
        header = QFrame()
        header.setStyleSheet("border-bottom: 1px solid rgba(0, 0, 0, 0.06);")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(28, 20, 28, 20)

        dlg_title = QLabel(_('nav_settings'))
        dlg_title.setStyleSheet("""
            font-family: 'Space Grotesk', 'Inter Variable', sans-serif;
            font-size: 20px; font-weight: 600; color: #1D1D1F; border: none;
        """)
        header_layout.addWidget(dlg_title)
        header_layout.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #AEAEB2; font-size: 18px; }
            QPushButton:hover { color: #1D1D1F; }
        """)
        close_btn.clicked.connect(self.reject)
        header_layout.addWidget(close_btn)

        layout.addWidget(header)

        # === 标签栏 ===
        self.tabs = QTabWidget()
        self.tabs.setAccessibleName(_('nav_settings'))
        # 禁用文字省略，確保標籤完整顯示
        self.tabs.tabBar().setElideMode(Qt.TextElideMode.ElideNone)
        self.tabs.tabBar().setExpanding(False)
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
            }
            QTabBar {
                border-bottom: 1px solid rgba(0, 0, 0, 0.06);
            }
            QTabBar::tab {
                background: transparent;
                color: #86868B;
                padding: 14px 28px;
                min-width: 80px;
                border: none;
                border-bottom: 2px solid transparent;
                font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
                font-size: 14px;
            }
            QTabBar::tab:selected {
                color: #1D1D1F;
                border-bottom: 2px solid #DC2626;
                font-weight: 500;
            }
            QTabBar::tab:hover {
                color: #1D1D1F;
            }
            QGroupBox {
                border: none;
                font-weight: 600;
                font-size: 15px;
                color: #1D1D1F;
                padding-top: 24px;
                margin-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 0;
                padding: 0;
            }
        """)

        # === 标签页 1: OCR 引擎 ===
        ocr_tab = self._create_ocr_tab()
        self.tabs.addTab(ocr_tab, _('tab_ocr_engine'))

        # === 标签页 2: 匹配参数 ===
        matching_tab = self._create_matching_tab()
        self.tabs.addTab(matching_tab, _('tab_matching'))

        # === 标签页 3: 性能优化 ===
        performance_tab = self._create_performance_tab()
        self.tabs.addTab(performance_tab, _('tab_performance'))

        # === 标签页 4: 导出设置 ===
        export_tab = self._create_export_tab()
        self.tabs.addTab(export_tab, _('tab_export'))

        layout.addWidget(self.tabs, 1)

        # === 底部按钮栏 ===
        footer = QFrame()
        footer.setStyleSheet("border-top: 1px solid rgba(0, 0, 0, 0.06);")
        btn_layout = QHBoxLayout(footer)
        btn_layout.setContentsMargins(28, 20, 28, 20)
        btn_layout.addStretch()

        cancel_btn = QPushButton(_('cancel'))
        cancel_btn.setAccessibleName("取消按钮")
        cancel_btn.setToolTip("取消更改 (Esc)")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF; color: #1D1D1F;
                border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px;
                padding: 10px 24px;
                font-family: 'Space Grotesk', 'Inter Variable', sans-serif;
                font-size: 13px; font-weight: 500;
            }
            QPushButton:hover { background-color: #F5F5F5; }
        """)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("保存设置")
        save_btn.setDefault(True)
        save_btn.setAccessibleName("保存按钮")
        save_btn.setToolTip("保存设置 (Enter)")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC2626; color: #FFFFFF;
                border: none; border-radius: 8px;
                padding: 10px 24px;
                font-family: 'Space Grotesk', 'Inter Variable', sans-serif;
                font-size: 13px; font-weight: 500;
            }
            QPushButton:hover { background-color: #B91C1C; }
        """)
        save_btn.clicked.connect(self._save)

        btn_layout.setSpacing(12)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addWidget(footer)

    def _create_ocr_tab(self) -> QWidget:
        """创建 OCR 引擎标签页 - 精确匹配 Pencil 设计"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(24)
        layout.setContentsMargins(28, 28, 28, 28)

        # 区块标题
        section_title = QLabel(_('ocr_group_title'))
        section_title.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-weight: 600; font-size: 15px; color: #1D1D1F;
            background: transparent; border: none;
        """)
        layout.addWidget(section_title)

        # === 单选框组 ===
        radio_group_layout = QVBoxLayout()
        radio_group_layout.setSpacing(12)

        # PaddleOCR 选项框 (粉色高亮 + 红色边框)
        paddle_frame = QFrame()
        paddle_frame.setStyleSheet("""
            QFrame { background-color: #FEF2F2; border: 1px solid #DC2626; border-radius: 8px; }
        """)
        paddle_inner = QHBoxLayout(paddle_frame)
        paddle_inner.setContentsMargins(20, 16, 20, 16)
        paddle_inner.setSpacing(14)

        # 自定义单选按钮（隐藏原生外观，用于逻辑）
        self.paddle_radio = QRadioButton()
        self.paddle_radio.setStyleSheet("""
            QRadioButton { background: transparent; spacing: 0; }
            QRadioButton::indicator { width: 18px; height: 18px; }
        """)
        self.paddle_radio.setAccessibleName("PaddleOCR引擎选项")
        paddle_inner.addWidget(self.paddle_radio)

        # 名称 + 描述 (垂直排列)
        paddle_info = QVBoxLayout()
        paddle_info.setSpacing(2)
        paddle_name = QLabel(_('ocr_paddle_label'))
        paddle_name.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-size: 14px; font-weight: 500; color: #1D1D1F;
            background: transparent; border: none;
        """)
        paddle_info.addWidget(paddle_name)
        paddle_desc = QLabel(_('ocr_paddle_desc'))
        paddle_desc.setStyleSheet("font-size: 12px; color: #86868B; background: transparent; border: none;")
        paddle_info.addWidget(paddle_desc)
        paddle_inner.addLayout(paddle_info, 1)

        # 推荐 badge
        recommend_badge = QLabel("推荐")
        recommend_badge.setStyleSheet("""
            QLabel {
                background-color: #22C55E; color: #FFFFFF;
                padding: 3px 8px; font-size: 10px; font-weight: 600; border-radius: 8px;
            }
        """)
        paddle_inner.addWidget(recommend_badge)
        radio_group_layout.addWidget(paddle_frame)

        # Gemini 选项框 (灰色边框)
        gemini_frame = QFrame()
        gemini_frame.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px; }
        """)
        gemini_inner = QHBoxLayout(gemini_frame)
        gemini_inner.setContentsMargins(20, 16, 20, 16)
        gemini_inner.setSpacing(14)

        self.gemini_radio = QRadioButton()
        self.gemini_radio.setStyleSheet("""
            QRadioButton { background: transparent; spacing: 0; }
            QRadioButton::indicator { width: 18px; height: 18px; }
        """)
        self.gemini_radio.setAccessibleName("Gemini API引擎选项")
        gemini_inner.addWidget(self.gemini_radio)

        gemini_info = QVBoxLayout()
        gemini_info.setSpacing(2)
        gemini_name = QLabel(_('ocr_gemini_label'))
        gemini_name.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-size: 14px; font-weight: 500; color: #1D1D1F;
            background: transparent; border: none;
        """)
        gemini_info.addWidget(gemini_name)
        gemini_desc = QLabel(_('ocr_gemini_desc'))
        gemini_desc.setStyleSheet("font-size: 12px; color: #86868B; background: transparent; border: none;")
        gemini_info.addWidget(gemini_desc)
        gemini_inner.addLayout(gemini_info, 1)
        radio_group_layout.addWidget(gemini_frame)

        layout.addLayout(radio_group_layout)

        # === API Key 区域 ===
        api_section = QVBoxLayout()
        api_section.setSpacing(10)

        api_label = QLabel(_('api_key_label'))
        api_label.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-weight: 500; font-size: 13px; color: #1D1D1F;
            background: transparent; border: none;
        """)
        api_section.addWidget(api_label)

        # 输入行: input + 测试连接按钮
        api_row = QHBoxLayout()
        api_row.setSpacing(8)

        self.api_key_input = ApiKeyInput()
        self.api_key_input.test_requested.connect(self._test_api_connection)
        api_row.addWidget(self.api_key_input)

        api_section.addLayout(api_row)

        # 测试结果标签
        self.api_test_result = QLabel("")
        self.api_test_result.setStyleSheet("font-size: 11px; padding: 2px 0;")
        self.api_test_result.setWordWrap(True)
        api_section.addWidget(self.api_test_result)

        layout.addLayout(api_section)

        # 按钮组
        self.ocr_group = QButtonGroup(self)
        self.ocr_group.addButton(self.paddle_radio, 0)
        self.ocr_group.addButton(self.gemini_radio, 1)

        # 连接信号
        self.paddle_radio.toggled.connect(self._on_engine_changed)
        self.gemini_radio.toggled.connect(self._on_engine_changed)

        layout.addStretch()

        # 深色模式 (底部，用分隔线隔开)
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: rgba(0, 0, 0, 0.06); max-height: 1px; border: none;")
        layout.addWidget(sep)

        appearance_row = QHBoxLayout()
        self.dark_mode_checkbox = QCheckBox("深色模式")
        self.dark_mode_checkbox.setStyleSheet("""
            QCheckBox {
                font-size: 14px;
                color: #1D1D1F;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #D1D1D6;
                border-radius: 4px;
                background: #FFFFFF;
            }
            QCheckBox::indicator:hover {
                border-color: #C45C48;
            }
            QCheckBox::indicator:checked {
                background: #C45C48;
                border-color: #C45C48;
            }
        """)
        self.dark_mode_checkbox.setToolTip("启用深色主题以减少眼睛疲劳")
        self.dark_mode_checkbox.setAccessibleName("深色模式选项")
        appearance_row.addWidget(self.dark_mode_checkbox)
        appearance_row.addStretch()
        layout.addLayout(appearance_row)

        return tab
        
    def _create_matching_tab(self) -> QWidget:
        """创建匹配参数标签页 - 简洁风格"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(24)
        layout.setContentsMargins(28, 28, 28, 28)

        # === 阈值设置区块 ===
        section_title = QLabel("匹配阈值")
        section_title.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-weight: 600; font-size: 15px; color: #1D1D1F;
        """)
        layout.addWidget(section_title)

        # 阈值卡片
        threshold_frame = QFrame()
        threshold_frame.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px; }
        """)
        threshold_inner = QVBoxLayout(threshold_frame)
        threshold_inner.setContentsMargins(16, 16, 16, 16)
        threshold_inner.setSpacing(16)

        slider_style = """
            QSlider::groove:horizontal { height: 4px; background: #E5E5EA; border-radius: 2px; }
            QSlider::handle:horizontal { width: 16px; height: 16px; margin: -6px 0;
                background: #FFFFFF; border: 2px solid #C45C48; border-radius: 8px; }
            QSlider::sub-page:horizontal { background: #C45C48; border-radius: 2px; }
        """

        # 高置信度阈值
        high_row = QHBoxLayout()
        high_label = QLabel("高置信度")
        high_label.setStyleSheet("font-size: 14px; color: #1D1D1F; min-width: 80px;")
        self.high_threshold_slider = QSlider(Qt.Orientation.Horizontal)
        self.high_threshold_slider.setRange(70, 100)
        self.high_threshold_slider.setValue(90)
        self.high_threshold_slider.setStyleSheet(slider_style)
        self.high_threshold_slider.setToolTip("控制严格匹配的标准，推荐 0.90")
        self.high_threshold_value = QLabel("0.90")
        self.high_threshold_value.setStyleSheet("font-size: 14px; color: #C45C48; font-weight: 500; min-width: 40px;")
        self.high_threshold_slider.valueChanged.connect(
            lambda v: self.high_threshold_value.setText(f"{v/100:.2f}")
        )
        self.high_threshold_slider.valueChanged.connect(self._validate_thresholds)
        high_row.addWidget(high_label)
        high_row.addWidget(self.high_threshold_slider, 1)
        high_row.addWidget(self.high_threshold_value)
        threshold_inner.addLayout(high_row)

        # 中置信度阈值
        medium_row = QHBoxLayout()
        medium_label = QLabel("中置信度")
        medium_label.setStyleSheet("font-size: 14px; color: #1D1D1F; min-width: 80px;")
        self.medium_threshold_slider = QSlider(Qt.Orientation.Horizontal)
        self.medium_threshold_slider.setRange(40, 80)
        self.medium_threshold_slider.setValue(60)
        self.medium_threshold_slider.setStyleSheet(slider_style)
        self.medium_threshold_slider.setToolTip("控制中等匹配的标准，推荐 0.60")
        self.medium_threshold_value = QLabel("0.60")
        self.medium_threshold_value.setStyleSheet("font-size: 14px; color: #C45C48; font-weight: 500; min-width: 40px;")
        self.medium_threshold_slider.valueChanged.connect(
            lambda v: self.medium_threshold_value.setText(f"{v/100:.2f}")
        )
        self.medium_threshold_slider.valueChanged.connect(self._validate_thresholds)
        medium_row.addWidget(medium_label)
        medium_row.addWidget(self.medium_threshold_slider, 1)
        medium_row.addWidget(self.medium_threshold_value)
        threshold_inner.addLayout(medium_row)

        # 低置信度阈值
        low_row = QHBoxLayout()
        low_label = QLabel("低置信度")
        low_label.setStyleSheet("font-size: 14px; color: #1D1D1F; min-width: 80px;")
        self.low_threshold_slider = QSlider(Qt.Orientation.Horizontal)
        self.low_threshold_slider.setRange(20, 50)
        self.low_threshold_slider.setValue(35)
        self.low_threshold_slider.setStyleSheet(slider_style)
        self.low_threshold_slider.setToolTip("控制潜在匹配的最低标准，推荐 0.35")
        self.low_threshold_value = QLabel("0.35")
        self.low_threshold_value.setStyleSheet("font-size: 14px; color: #C45C48; font-weight: 500; min-width: 40px;")
        self.low_threshold_slider.valueChanged.connect(
            lambda v: self.low_threshold_value.setText(f"{v/100:.2f}")
        )
        self.low_threshold_slider.valueChanged.connect(self._validate_thresholds)
        low_row.addWidget(low_label)
        low_row.addWidget(self.low_threshold_slider, 1)
        low_row.addWidget(self.low_threshold_value)
        threshold_inner.addLayout(low_row)

        layout.addWidget(threshold_frame)

        # 阈值验证提示
        self.threshold_warning = QLabel("")
        self.threshold_warning.setStyleSheet("color: #DC2626; font-size: 12px; margin-left: 4px;")
        self.threshold_warning.setWordWrap(True)
        layout.addWidget(self.threshold_warning)

        # 说明文字
        threshold_desc = QLabel("阈值越高匹配越严格，结果越少但更准确；阈值越低结果越多但可能包含误匹配")
        threshold_desc.setStyleSheet("color: #86868B; font-size: 12px; margin-left: 4px;")
        threshold_desc.setWordWrap(True)
        layout.addWidget(threshold_desc)

        layout.addStretch()
        return tab
        
    def _create_performance_tab(self) -> QWidget:
        """创建性能优化标签页 - 简洁风格"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(24)
        layout.setContentsMargins(28, 28, 28, 28)

        # === 并行处理区块 ===
        section1_title = QLabel("并行处理")
        section1_title.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-weight: 600; font-size: 15px; color: #1D1D1F;
        """)
        layout.addWidget(section1_title)

        # OCR并行进程数设置
        parallel_frame = QFrame()
        parallel_frame.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px; }
        """)
        parallel_inner = QHBoxLayout(parallel_frame)
        parallel_inner.setContentsMargins(16, 12, 16, 12)

        parallel_label = QLabel("OCR 并行进程数")
        parallel_label.setStyleSheet("font-size: 14px; color: #1D1D1F;")
        parallel_inner.addWidget(parallel_label)
        parallel_inner.addStretch()

        self.parallel_spin = QSpinBox()
        self.parallel_spin.setRange(1, 8)
        self.parallel_spin.setValue(self.settings.get('ocr_workers', min(os.cpu_count() or 2, 4)))
        self.parallel_spin.setFixedSize(90, 36)
        self.parallel_spin.setStyleSheet("""
            QSpinBox {
                background: #FFFFFF;
                border: 1px solid #E5E5EA;
                border-radius: 8px;
                padding: 0 12px;
                font-size: 14px;
                font-weight: 500;
                color: #1D1D1F;
            }
            QSpinBox:hover {
                border-color: #C45C48;
            }
            QSpinBox:focus {
                border-color: #C45C48;
                border-width: 2px;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                width: 20px;
                border: none;
                background: transparent;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background: rgba(0,0,0,0.05);
            }
            QSpinBox::up-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-bottom: 5px solid #86868B;
                width: 0; height: 0;
            }
            QSpinBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid #86868B;
                width: 0; height: 0;
            }
        """)
        self.parallel_spin.setToolTip("更多进程 = 更快速度，但需要更多内存")
        parallel_inner.addWidget(self.parallel_spin)

        layout.addWidget(parallel_frame)

        perf_desc = QLabel(f"当前 CPU 核心数: {os.cpu_count() or '未知'}，建议使用 {min(os.cpu_count() or 2, 4)} 个进程")
        perf_desc.setStyleSheet("color: #86868B; font-size: 12px; margin-left: 4px;")
        layout.addWidget(perf_desc)

        layout.addSpacing(8)

        # === 图像预处理区块 ===
        section2_title = QLabel("图像预处理")
        section2_title.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-weight: 600; font-size: 15px; color: #1D1D1F;
        """)
        layout.addWidget(section2_title)

        # 预处理选项卡片
        preprocess_frame = QFrame()
        preprocess_frame.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px; }
        """)
        preprocess_inner = QVBoxLayout(preprocess_frame)
        preprocess_inner.setContentsMargins(16, 12, 16, 12)
        preprocess_inner.setSpacing(10)

        # 複選框的統一樣式
        checkbox_style = """
            QCheckBox {
                font-size: 14px;
                color: #1D1D1F;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #D1D1D6;
                border-radius: 4px;
                background: #FFFFFF;
            }
            QCheckBox::indicator:hover {
                border-color: #C45C48;
            }
            QCheckBox::indicator:checked {
                background: #C45C48;
                border-color: #C45C48;
            }
            QCheckBox::indicator:checked:after {
                content: "";
            }
            QCheckBox:disabled {
                color: #AEAEB2;
            }
            QCheckBox::indicator:disabled {
                background: #F5F5F7;
                border-color: #E5E5EA;
            }
        """

        self.preprocess_enabled_checkbox = QCheckBox("启用图像预处理")
        self.preprocess_enabled_checkbox.setStyleSheet(checkbox_style + "QCheckBox { font-weight: 500; }")
        self.preprocess_enabled_checkbox.setToolTip("对图像进行预处理可以提升古籍OCR的识别准确率")
        preprocess_inner.addWidget(self.preprocess_enabled_checkbox)

        # 子选项（缩进）
        sub_options = QWidget()
        sub_layout = QVBoxLayout(sub_options)
        sub_layout.setContentsMargins(24, 4, 0, 0)
        sub_layout.setSpacing(10)

        sub_checkbox_style = checkbox_style.replace("14px", "13px").replace("#1D1D1F", "#3C3C43")

        self.denoise_checkbox = QCheckBox("去噪处理")
        self.denoise_checkbox.setStyleSheet(sub_checkbox_style)
        self.denoise_checkbox.setToolTip("去除图像中的噪点，提升文字清晰度")
        sub_layout.addWidget(self.denoise_checkbox)

        self.binarize_checkbox = QCheckBox("自适应二值化")
        self.binarize_checkbox.setStyleSheet(sub_checkbox_style)
        self.binarize_checkbox.setToolTip("将图像转换为黑白，增强文字与背景对比度")
        sub_layout.addWidget(self.binarize_checkbox)

        self.deskew_checkbox = QCheckBox("倾斜校正")
        self.deskew_checkbox.setStyleSheet(sub_checkbox_style)
        self.deskew_checkbox.setToolTip("自动检测并校正图像倾斜角度")
        sub_layout.addWidget(self.deskew_checkbox)

        preprocess_inner.addWidget(sub_options)
        layout.addWidget(preprocess_frame)

        preprocess_desc = QLabel("注意：预处理会增加处理时间，建议仅在 OCR 效果不佳时启用")
        preprocess_desc.setStyleSheet("color: #86868B; font-size: 12px; margin-left: 4px;")
        layout.addWidget(preprocess_desc)

        # 连接信号
        self.preprocess_enabled_checkbox.toggled.connect(self._on_preprocess_toggled)

        layout.addStretch()
        return tab
        
    def _create_export_tab(self) -> QWidget:
        """创建导出设置标签页 - 简洁风格"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(24)
        layout.setContentsMargins(28, 28, 28, 28)

        # === 导出格式区块 ===
        section_title = QLabel("报告格式")
        section_title.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-weight: 600; font-size: 15px; color: #1D1D1F;
        """)
        layout.addWidget(section_title)

        # 格式选择卡片
        format_frame = QFrame()
        format_frame.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid rgba(0, 0, 0, 0.06); border-radius: 8px; }
        """)
        format_inner = QHBoxLayout(format_frame)
        format_inner.setContentsMargins(16, 12, 16, 12)

        format_label = QLabel("默认导出格式")
        format_label.setStyleSheet("font-size: 14px; color: #1D1D1F;")
        format_inner.addWidget(format_label)
        format_inner.addStretch()

        self.export_format_combo = QComboBox()
        self.export_format_combo.addItem("HTML 报告", "html")
        self.export_format_combo.addItem("Excel 报告", "excel")
        self.export_format_combo.addItem("Word 报告", "word")
        self.export_format_combo.setFixedSize(150, 36)
        self.export_format_combo.setStyleSheet("""
            QComboBox {
                background: #FFFFFF;
                border: 1px solid #E5E5EA;
                border-radius: 8px;
                padding: 0 12px;
                font-size: 14px;
                font-weight: 500;
                color: #1D1D1F;
            }
            QComboBox:hover {
                border-color: #C45C48;
            }
            QComboBox:focus {
                border-color: #C45C48;
                border-width: 2px;
            }
            QComboBox::drop-down {
                border: none;
                width: 28px;
                subcontrol-position: right center;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #86868B;
                width: 0; height: 0;
            }
            QComboBox QAbstractItemView {
                background: #FFFFFF;
                border: 1px solid #E5E5EA;
                border-radius: 8px;
                padding: 4px;
                selection-background-color: #FEF2F2;
                selection-color: #C45C48;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 4px;
            }
            QComboBox QAbstractItemView::item:hover {
                background: #F5F5F7;
            }
        """)
        self.export_format_combo.setToolTip("处理完成后自动导出的报告格式")
        format_inner.addWidget(self.export_format_combo)

        layout.addWidget(format_frame)

        # 格式说明
        format_desc = QLabel("HTML 格式推荐，可在浏览器中查看并打印")
        format_desc.setStyleSheet("color: #86868B; font-size: 12px; margin-left: 4px;")
        layout.addWidget(format_desc)

        layout.addSpacing(16)

        # === 格式说明卡片 ===
        info_title = QLabel("格式说明")
        info_title.setStyleSheet("""
            font-family: 'SF Pro Text', 'PingFang SC', sans-serif;
            font-weight: 600; font-size: 15px; color: #1D1D1F;
        """)
        layout.addWidget(info_title)

        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame { background-color: #F5F5F7; border: none; border-radius: 8px; }
        """)
        info_inner = QVBoxLayout(info_frame)
        info_inner.setContentsMargins(16, 14, 16, 14)
        info_inner.setSpacing(8)

        formats_info = [
            ("HTML", "交互式报告，支持搜索和筛选，推荐使用"),
            ("Excel", "表格格式，便于数据分析和统计"),
            ("Word", "文档格式，便于编辑和打印"),
        ]

        for fmt, desc in formats_info:
            row = QHBoxLayout()
            fmt_label = QLabel(f"• {fmt}")
            fmt_label.setStyleSheet("font-size: 13px; color: #1D1D1F; font-weight: 500; min-width: 60px;")
            desc_label = QLabel(desc)
            desc_label.setStyleSheet("font-size: 13px; color: #6E6E73;")
            row.addWidget(fmt_label)
            row.addWidget(desc_label, 1)
            info_inner.addLayout(row)

        layout.addWidget(info_frame)

        layout.addStretch()
        return tab

    def _load_values(self):
        """加载设置值"""
        if self.settings.get("ocr_engine") == "gemini":
            self.gemini_radio.setChecked(True)
        else:
            self.paddle_radio.setChecked(True)

        self.api_key_input.setText(self.settings.get("gemini_api_key", ""))
        self._on_engine_changed()

        # 加载主题设置
        theme_value = self.settings.get("theme", "light")
        self.dark_mode_checkbox.setChecked(theme_value == "dark")

        # 加载图像预处理设置
        self.preprocess_enabled_checkbox.setChecked(self.settings.get("preprocess_enabled", False))
        self.denoise_checkbox.setChecked(self.settings.get("preprocess_denoise", True))
        self.binarize_checkbox.setChecked(self.settings.get("preprocess_binarize", True))
        self.deskew_checkbox.setChecked(self.settings.get("preprocess_deskew", False))
        self._on_preprocess_toggled()

        # 加载匹配阈值设置
        high_threshold = self.settings.get("high_threshold", 0.9)
        medium_threshold = self.settings.get("medium_threshold", 0.6)
        low_threshold = self.settings.get("low_threshold", 0.35)
        self.high_threshold_slider.setValue(int(high_threshold * 100))
        self.medium_threshold_slider.setValue(int(medium_threshold * 100))
        self.low_threshold_slider.setValue(int(low_threshold * 100))

        # 加载导出格式设置
        export_format = self.settings.get("default_export_format", "html")
        index = self.export_format_combo.findData(export_format)
        if index >= 0:
            self.export_format_combo.setCurrentIndex(index)

    def _on_engine_changed(self):
        """OCR引擎选择改变"""
        is_gemini = self.gemini_radio.isChecked()
        self.api_key_input.setEnabled(is_gemini)

    def _on_preprocess_toggled(self):
        """图像预处理启用状态改变"""
        is_enabled = self.preprocess_enabled_checkbox.isChecked()
        self.denoise_checkbox.setEnabled(is_enabled)
        self.binarize_checkbox.setEnabled(is_enabled)
        self.deskew_checkbox.setEnabled(is_enabled)

    def _validate_thresholds(self):
        """验证阈值设置：确保高 > 中 > 低"""
        high = self.high_threshold_slider.value()
        medium = self.medium_threshold_slider.value()
        low = self.low_threshold_slider.value()

        if high <= medium:
            self.threshold_warning.setText("⚠️ 警告：高置信度阈值必须大于中置信度阈值")
            return False
        elif medium <= low:
            self.threshold_warning.setText("⚠️ 警告：中置信度阈值必须大于低置信度阈值")
            return False
        else:
            self.threshold_warning.setText("")
            return True

    def _test_api_connection(self, api_key: str):
        """测试API连接"""
        self.api_test_result.setText("正在测试连接...")
        self.api_test_result.setStyleSheet("color: #3B82F6; font-size: 11px;")
        
        # 在后台线程中测试
        self._test_thread = TestApiThread(api_key)
        self._test_thread.finished.connect(self._on_test_finished)
        self._test_thread.start()
        
    def _on_test_finished(self, success: bool, message: str):
        """API测试完成回调"""
        if success:
            self.api_test_result.setText(f"✓ {message}")
            self.api_test_result.setStyleSheet("color: #22C55E; font-size: 11px;")
        else:
            self.api_test_result.setText(f"✗ {message}")
            self.api_test_result.setStyleSheet("color: #EF4444; font-size: 11px;")

    def _save(self):
        """保存设置"""
        if self.gemini_radio.isChecked():
            api_key = self.api_key_input.text().strip()
            if not api_key:
                # 切换到API密钥标签页并显示错误
                self.tabs.setCurrentIndex(0)
                QMessageBox.warning(
                    self, "提示",
                    "使用Gemini需要填入API密钥。\n"
                    "如果没有密钥，请选择PaddleOCR。"
                )
                return
            self.settings["ocr_engine"] = "gemini"
            self.settings["gemini_api_key"] = api_key
        else:
            self.settings["ocr_engine"] = "paddle"

        # 验证匹配阈值
        if not self._validate_thresholds():
            # 切换到匹配参数标签页
            self.tabs.setCurrentIndex(1)
            QMessageBox.warning(
                self, "提示",
                "匹配阈值设置无效。\n"
                "请确保：高置信度 > 中置信度 > 低置信度"
            )
            return

        # 保存并行进程数
        self.settings["ocr_workers"] = self.parallel_spin.value()

        # 保存匹配阈值设置
        self.settings["high_threshold"] = self.high_threshold_slider.value() / 100.0
        self.settings["medium_threshold"] = self.medium_threshold_slider.value() / 100.0
        self.settings["low_threshold"] = self.low_threshold_slider.value() / 100.0

        # 保存图像预处理设置
        self.settings["preprocess_enabled"] = self.preprocess_enabled_checkbox.isChecked()
        self.settings["preprocess_denoise"] = self.denoise_checkbox.isChecked()
        self.settings["preprocess_binarize"] = self.binarize_checkbox.isChecked()
        self.settings["preprocess_deskew"] = self.deskew_checkbox.isChecked()

        # 保存主题设置(dark mode is stored but not applied in new design)
        if self.dark_mode_checkbox.isChecked():
            self.settings["theme"] = "dark"
        else:
            self.settings["theme"] = "light"

        # 保存导出格式设置
        self.settings["default_export_format"] = self.export_format_combo.currentData()

        save_settings(self.settings)
        self.accept()

    def get_ocr_engine(self) -> str:
        """获取选择的OCR引擎"""
        return self.settings.get("ocr_engine", "paddle")

    def get_gemini_api_key(self) -> str:
        """获取Gemini API密钥"""
        return self.settings.get("gemini_api_key", "")

    def get_ocr_workers(self) -> int:
        """获取OCR并行进程数"""
        return self.settings.get("ocr_workers", min(os.cpu_count() or 2, 4))

    def get_preprocess_enabled(self) -> bool:
        """获取图像预处理启用状态"""
        return self.settings.get("preprocess_enabled", False)

    def get_preprocess_denoise(self) -> bool:
        """获取去噪设置"""
        return self.settings.get("preprocess_denoise", True)

    def get_preprocess_binarize(self) -> bool:
        """获取二值化设置"""
        return self.settings.get("preprocess_binarize", True)

    def get_preprocess_deskew(self) -> bool:
        """获取倾斜校正设置"""
        return self.settings.get("preprocess_deskew", False)

    def get_high_threshold(self) -> float:
        """获取高置信度阈值"""
        return self.settings.get("high_threshold", 0.9)

    def get_medium_threshold(self) -> float:
        """获取中置信度阈值"""
        return self.settings.get("medium_threshold", 0.6)

    def get_low_threshold(self) -> float:
        """获取低置信度阈值"""
        return self.settings.get("low_threshold", 0.35)

    def get_default_export_format(self) -> str:
        """获取默认导出格式"""
        return self.settings.get("default_export_format", "html")


# 导入QTimer用于延迟操作
from PyQt6.QtCore import QTimer
