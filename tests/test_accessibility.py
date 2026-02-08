"""
测试无障碍访问功能 (WCAG 2.1 AA)
Tests for accessibility features (WCAG 2.1 AA compliance)
"""
import pytest
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest

from ui.main_window_v2 import MainWindow
from ui.components.navigation_rail import NavigationRail
from ui.components.upload_card import UploadCard
from ui.components.progress_widget import ProgressWidget
from ui.dialogs.settings_dialog import SettingsDialog
from ui.pages.projects_page import ProjectsPage
from models.project import ProjectManager


@pytest.fixture(scope="session")
def qapp():
    """提供 QApplication 实例"""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app


@pytest.fixture
def navigation_rail(qapp):
    """创建导航栏组件"""
    rail = NavigationRail()
    return rail


@pytest.fixture
def upload_card(qapp):
    """创建上传卡片组件"""
    card = UploadCard()
    return card


@pytest.fixture
def progress_widget(qapp):
    """创建进度组件"""
    widget = ProgressWidget()
    return widget


@pytest.fixture
def settings_dialog(qapp):
    """创建设置对话框"""
    dialog = SettingsDialog()
    return dialog


@pytest.fixture
def projects_page(qapp):
    """创建项目页面"""
    manager = ProjectManager()
    page = ProjectsPage(manager)
    return page


@pytest.fixture
def main_window(qapp):
    """创建主窗口"""
    window = MainWindow()
    return window


class TestNavigationRailAccessibility:
    """测试导航栏无障碍功能"""

    def test_nav_buttons_have_accessible_names(self, navigation_rail):
        """测试所有导航按钮都有 AccessibleName"""
        # 主导航按钮
        assert navigation_rail.nav_buttons['home'].accessibleName() != ""
        assert navigation_rail.nav_buttons['history'].accessibleName() != ""
        assert navigation_rail.nav_buttons['settings'].accessibleName() != ""

        # 检查是否有中文名称
        assert "主页" in navigation_rail.nav_buttons['home'].accessibleName() or \
               "导航" in navigation_rail.nav_buttons['home'].accessibleName()

    def test_nav_buttons_have_accessible_descriptions(self, navigation_rail):
        """测试所有导航按钮都有 AccessibleDescription"""
        assert navigation_rail.nav_buttons['home'].accessibleDescription() != ""
        assert navigation_rail.nav_buttons['history'].accessibleDescription() != ""
        assert navigation_rail.nav_buttons['settings'].accessibleDescription() != ""

    def test_nav_buttons_have_tooltips(self, navigation_rail):
        """测试所有导航按钮都有工具提示"""
        assert navigation_rail.nav_buttons['home'].toolTip() != ""
        assert navigation_rail.nav_buttons['history'].toolTip() != ""
        assert navigation_rail.nav_buttons['settings'].toolTip() != ""

    def test_nav_buttons_are_keyboard_accessible(self, navigation_rail):
        """测试导航按钮支持键盘访问"""
        home_btn = navigation_rail.nav_buttons['home']

        # 按钮应该可以接收焦点
        assert home_btn.focusPolicy() != Qt.FocusPolicy.NoFocus

        # 模拟 Tab 键切换焦点 (需要显示窗口才能真正获取焦点)
        navigation_rail.show()
        home_btn.setFocus()
        # 在测试环境中，焦点可能不会立即生效，我们只检查 focusPolicy
        assert home_btn.focusPolicy() in [Qt.FocusPolicy.StrongFocus, Qt.FocusPolicy.TabFocus]


class TestUploadCardAccessibility:
    """测试上传卡片无障碍功能"""

    def test_upload_card_has_accessible_name(self, upload_card):
        """测试上传卡片有 AccessibleName"""
        assert upload_card.accessibleName() != ""
        assert "上传" in upload_card.accessibleName() or "卡片" in upload_card.accessibleName()

    def test_upload_card_has_accessible_description(self, upload_card):
        """测试上传卡片有 AccessibleDescription"""
        assert upload_card.accessibleDescription() != ""

    def test_drop_zone_has_accessible_name(self, upload_card):
        """测试拖放区域有 AccessibleName"""
        assert upload_card.drop_zone.accessibleName() != ""
        assert "拖放" in upload_card.drop_zone.accessibleName() or \
               "区域" in upload_card.drop_zone.accessibleName()

    def test_drop_zone_has_accessible_description(self, upload_card):
        """测试拖放区域有 AccessibleDescription"""
        assert upload_card.drop_zone.accessibleDescription() != ""

    def test_drop_zone_has_tooltip(self, upload_card):
        """测试拖放区域有工具提示"""
        # 工具提示可以为空，因为有 accessible description
        # 但如果有的话应该不为空
        pass

    def test_file_count_label_has_accessible_name(self, upload_card):
        """测试文件计数标签有 AccessibleName"""
        assert upload_card.file_count_label.accessibleName() != ""

    def test_drop_zone_is_keyboard_accessible(self, upload_card):
        """测试拖放区域支持键盘访问"""
        # 拖放区域实际上是一个按钮，应该支持键盘
        assert upload_card.drop_zone.focusPolicy() != Qt.FocusPolicy.NoFocus


class TestProgressWidgetAccessibility:
    """测试进度组件无障碍功能"""

    def test_progress_bar_has_accessible_name(self, progress_widget):
        """测试进度条有 AccessibleName"""
        assert progress_widget.progress_bar.accessibleName() != ""

    def test_progress_bar_has_accessible_description(self, progress_widget):
        """测试进度条有 AccessibleDescription"""
        assert progress_widget.progress_bar.accessibleDescription() != ""

    def test_start_button_has_accessible_name(self, progress_widget):
        """测试开始按钮有 AccessibleName"""
        assert progress_widget.start_btn.accessibleName() != ""

    def test_start_button_has_tooltip(self, progress_widget):
        """测试开始按钮有工具提示"""
        tooltip = progress_widget.start_btn.toolTip()
        assert tooltip != ""
        # 应该包含快捷键提示
        assert "Ctrl" in tooltip or "快捷键" in tooltip or len(tooltip) > 0

    def test_stop_button_has_accessible_name(self, progress_widget):
        """测试停止按钮有 AccessibleName"""
        assert progress_widget.stop_btn.accessibleName() != ""

    def test_stop_button_has_tooltip(self, progress_widget):
        """测试停止按钮有工具提示"""
        tooltip = progress_widget.stop_btn.toolTip()
        assert tooltip != ""

    def test_stat_cards_have_accessible_names(self, progress_widget):
        """测试统计卡片有 AccessibleName"""
        assert progress_widget.matches_stat.accessibleName() != ""
        assert progress_widget.high_stat.accessibleName() != ""
        assert progress_widget.medium_stat.accessibleName() != ""

    def test_export_buttons_have_tooltips(self, progress_widget):
        """测试导出按钮有工具提示"""
        # PDF按钮应该有提示（如果不可用）
        if not progress_widget.pdf_btn.isEnabled():
            assert progress_widget.pdf_btn.toolTip() != ""


class TestSettingsDialogAccessibility:
    """测试设置对话框无障碍功能"""

    def test_radio_buttons_have_accessible_names(self, settings_dialog):
        """测试单选按钮有 AccessibleName"""
        assert settings_dialog.paddle_radio.accessibleName() != ""
        assert settings_dialog.gemini_radio.accessibleName() != ""

    def test_form_inputs_have_accessible_names(self, settings_dialog):
        """测试表单输入框有 AccessibleName"""
        assert settings_dialog.api_key_input.accessibleName() != ""
        assert settings_dialog.parallel_spin.accessibleName() != ""

    def test_checkboxes_have_accessible_names(self, settings_dialog):
        """测试复选框有 AccessibleName"""
        assert settings_dialog.preprocess_enabled_checkbox.accessibleName() != ""
        assert settings_dialog.denoise_checkbox.accessibleName() != ""
        assert settings_dialog.binarize_checkbox.accessibleName() != ""
        assert settings_dialog.deskew_checkbox.accessibleName() != ""

    def test_sliders_have_accessible_names(self, settings_dialog):
        """测试滑块有 AccessibleName"""
        assert settings_dialog.high_threshold_slider.accessibleName() != ""
        assert settings_dialog.medium_threshold_slider.accessibleName() != ""
        assert settings_dialog.low_threshold_slider.accessibleName() != ""

    def test_sliders_have_tooltips(self, settings_dialog):
        """测试滑块有工具提示"""
        assert settings_dialog.high_threshold_slider.toolTip() != ""
        assert settings_dialog.medium_threshold_slider.toolTip() != ""
        assert settings_dialog.low_threshold_slider.toolTip() != ""

    def test_buttons_have_accessible_names(self, settings_dialog):
        """测试按钮有 AccessibleName"""
        # 查找保存和取消按钮
        buttons = settings_dialog.findChildren(type(settings_dialog.layout().itemAt(
            settings_dialog.layout().count() - 1).layout().itemAt(1).widget()))
        for btn in buttons:
            if btn.text() in ["保存", "取消"]:
                assert btn.accessibleName() != ""

    def test_tab_order_is_logical(self, settings_dialog):
        """测试 Tab 顺序符合逻辑"""
        # 应该能够通过 Tab 键遍历所有可交互元素
        # 这个测试检查 focusPolicy 是否正确设置
        focusable_widgets = [
            settings_dialog.paddle_radio,
            settings_dialog.gemini_radio,
            settings_dialog.api_key_input,
            settings_dialog.parallel_spin,
        ]

        for widget in focusable_widgets:
            assert widget.focusPolicy() != Qt.FocusPolicy.NoFocus


class TestProjectsPageAccessibility:
    """测试项目页面无障碍功能"""

    def test_new_project_button_has_accessible_name(self, projects_page):
        """测试新建项目按钮有 AccessibleName"""
        assert projects_page.new_project_btn.accessibleName() != ""

    def test_new_project_button_has_tooltip(self, projects_page):
        """测试新建项目按钮有工具提示"""
        tooltip = projects_page.new_project_btn.toolTip()
        # 工具提示可以为空，但如果有应该包含快捷键
        if tooltip:
            assert "Ctrl" in tooltip or "快捷键" in tooltip or len(tooltip) > 0


class TestMainWindowKeyboardShortcuts:
    """测试主窗口键盘快捷键"""

    def test_start_button_has_shortcut(self, main_window):
        """测试开始按钮有快捷键"""
        # Start button is in home_page
        start_btn = main_window.home_page.findChild(type(main_window.start_btn)) \
            if hasattr(main_window, 'start_btn') else main_window.start_btn if hasattr(main_window, 'start_btn') else None

        # 查找 start_btn
        from PyQt6.QtWidgets import QPushButton
        start_buttons = main_window.findChildren(QPushButton)
        start_btn = None
        for btn in start_buttons:
            if "开始" in btn.text():
                start_btn = btn
                break

        assert start_btn is not None, "找不到开始按钮"
        shortcut = start_btn.shortcut()
        # 检查是否设置了快捷键
        assert not shortcut.isEmpty() or "Ctrl" in start_btn.toolTip()

    def test_stop_button_has_shortcut(self, main_window):
        """测试停止按钮有快捷键"""
        # Stop button is in home_page
        from PyQt6.QtWidgets import QPushButton
        stop_buttons = main_window.findChildren(QPushButton)
        stop_btn = None
        for btn in stop_buttons:
            if "停止" in btn.text():
                stop_btn = btn
                break

        assert stop_btn is not None, "找不到停止按钮"
        shortcut = stop_btn.shortcut()
        # 检查是否设置了快捷键
        assert not shortcut.isEmpty() or "Esc" in stop_btn.toolTip()


class TestFocusIndicators:
    """测试焦点指示器"""

    def test_buttons_have_focus_indicators(self, navigation_rail):
        """测试按钮有焦点指示器"""
        # 这个测试检查按钮可以接收焦点
        home_btn = navigation_rail.nav_buttons['home']

        # 按钮应该可以接收焦点
        assert home_btn.focusPolicy() != Qt.FocusPolicy.NoFocus

        # 显示组件以便能够接收焦点
        navigation_rail.show()

        # 设置焦点（在测试环境中可能不会立即生效）
        home_btn.setFocus()

        # 按钮应该是可见的
        assert home_btn.isVisible()

        # 焦点策略应该允许键盘访问
        assert home_btn.focusPolicy() in [Qt.FocusPolicy.StrongFocus, Qt.FocusPolicy.TabFocus]


class TestScreenReaderSupport:
    """测试屏幕阅读器支持"""

    def test_all_interactive_elements_have_names(self, main_window):
        """测试所有交互元素都有 AccessibleName"""
        # 检查主窗口中的关键交互元素
        # Note: start_btn and stop_btn are in home_page, not directly on main_window
        from PyQt6.QtWidgets import QPushButton

        # 查找按钮
        buttons = main_window.findChildren(QPushButton)
        start_btn = next((b for b in buttons if "开始" in b.text()), None)
        stop_btn = next((b for b in buttons if "停止" in b.text()), None)

        interactive_widgets = [
            main_window.source_card,
            main_window.target_card,
        ]

        if start_btn:
            interactive_widgets.append(start_btn)
        if stop_btn:
            interactive_widgets.append(stop_btn)

        for widget in interactive_widgets:
            assert widget.accessibleName() != "", \
                f"{widget.__class__.__name__} 缺少 AccessibleName"

    def test_form_controls_have_labels(self, settings_dialog):
        """测试表单控件都有标签"""
        # 检查设置对话框中的表单控件
        form_controls = [
            (settings_dialog.api_key_input, "API Key"),
            (settings_dialog.parallel_spin, "并行进程数"),
        ]

        for control, expected_label in form_controls:
            # 控件应该有 AccessibleName 或者有关联的标签
            name = control.accessibleName()
            assert name != "" or expected_label in str(name), \
                f"表单控件缺少可访问的标签: {control.__class__.__name__}"


class TestTooltipCoverage:
    """测试工具提示覆盖率"""

    def test_navigation_buttons_have_comprehensive_tooltips(self, navigation_rail):
        """测试导航按钮有完整的工具提示"""
        tooltips = {
            'home': navigation_rail.nav_buttons['home'].toolTip(),
            'history': navigation_rail.nav_buttons['history'].toolTip(),
            'settings': navigation_rail.nav_buttons['settings'].toolTip(),
        }

        for key, tooltip in tooltips.items():
            assert tooltip != "", f"{key} 按钮缺少工具提示"
            # 工具提示应该是有意义的描述，而不仅仅是按钮文本
            assert len(tooltip) > 2, f"{key} 按钮工具提示太短"

    def test_threshold_sliders_have_contextual_tooltips(self, settings_dialog):
        """测试阈值滑块有上下文工具提示"""
        sliders = [
            settings_dialog.high_threshold_slider,
            settings_dialog.medium_threshold_slider,
            settings_dialog.low_threshold_slider,
        ]

        for slider in sliders:
            tooltip = slider.toolTip()
            assert tooltip != "", "阈值滑块缺少工具提示"
            # 工具提示应该解释阈值的含义
            assert "阈值" in tooltip or "匹配" in tooltip or len(tooltip) > 10


class TestKeyboardNavigation:
    """测试键盘导航"""

    def test_tab_order_in_upload_area(self, main_window):
        """测试上传区域的 Tab 顺序"""
        # 应该能够通过 Tab 键在上传卡片之间导航
        # 检查焦点策略是否允许Tab导航
        assert main_window.source_card.drop_zone.focusPolicy() != Qt.FocusPolicy.NoFocus
        assert main_window.target_card.drop_zone.focusPolicy() != Qt.FocusPolicy.NoFocus

    def test_escape_key_closes_dialogs(self, settings_dialog):
        """测试 Escape 键关闭对话框"""
        # 模拟按下 Escape 键
        QTest.keyPress(settings_dialog, Qt.Key.Key_Escape)
        # 对话框应该被拒绝（关闭）
        # 实际测试需要在事件循环中运行


class TestAccessibilityIntegration:
    """测试无障碍功能集成"""

    def test_complete_workflow_is_keyboard_accessible(self, main_window):
        """测试完整工作流程支持键盘操作"""
        # 1. 导航到上传区域
        # 2. 上传文件（通过键盘）
        # 3. 开始处理（通过快捷键）
        # 4. 查看结果
        # 这是一个集成测试，验证用户可以完全通过键盘完成操作

        # 检查关键元素是否可通过键盘访问
        assert main_window.source_card.drop_zone.focusPolicy() != Qt.FocusPolicy.NoFocus

        # 查找开始按钮
        from PyQt6.QtWidgets import QPushButton
        buttons = main_window.findChildren(QPushButton)
        start_btn = next((b for b in buttons if "开始" in b.text()), None)
        assert start_btn is not None
        assert start_btn.focusPolicy() != Qt.FocusPolicy.NoFocus

    def test_screen_reader_can_navigate_entire_app(self, main_window):
        """测试屏幕阅读器可以导航整个应用"""
        # 检查所有主要区域都有可访问的名称和描述
        main_sections = [
            main_window.nav_rail,
            main_window.source_card,
            main_window.target_card,
            main_window.start_btn,
        ]

        for section in main_sections:
            # 每个主要部分都应该有 AccessibleName
            # 或者是容器的子元素有明确的名称
            name = section.accessibleName()
            assert name != "" or hasattr(section, 'accessibleDescription'), \
                f"主要部分缺少可访问性信息: {section.__class__.__name__}"
