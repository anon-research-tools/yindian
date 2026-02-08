#!/usr/bin/env python3
"""
响应式架构测试
Tests for responsive architecture across different breakpoints
"""
import sys
import pytest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QSize

from ui.styles.responsive import get_responsive_manager, ResponsiveManager
from ui.components.navigation_rail import NavigationRail, NavButton
from ui.components.upload_card import UploadCard
from ui.main_window_v2 import MainWindow


@pytest.fixture(scope='module')
def qapp():
    """提供QApplication实例"""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app


class TestResponsiveManager:
    """测试响应式管理器"""

    def test_breakpoint_calculation(self):
        """测试断点计算"""
        manager = ResponsiveManager()

        # xs: < 1024px
        manager.update_window_size(800, 600)
        assert manager.get_breakpoint() == 'xs'

        # sm: 1024-1279px
        manager.update_window_size(1024, 768)
        assert manager.get_breakpoint() == 'sm'

        manager.update_window_size(1200, 800)
        assert manager.get_breakpoint() == 'sm'

        # md: 1280-1599px
        manager.update_window_size(1440, 900)
        assert manager.get_breakpoint() == 'md'

        # lg: 1600-1919px
        manager.update_window_size(1600, 1000)
        assert manager.get_breakpoint() == 'lg'

        # xl: 1920-2559px
        manager.update_window_size(1920, 1080)
        assert manager.get_breakpoint() == 'xl'

        # 2xl: >= 2560px
        manager.update_window_size(3840, 2160)
        assert manager.get_breakpoint() == '2xl'

    def test_nav_width_responsive(self):
        """测试导航栏宽度响应式调整"""
        manager = ResponsiveManager()

        # 小屏幕: 48px
        manager.update_window_size(1024, 768)
        assert manager.get_nav_width() == 48

        manager.update_window_size(800, 600)
        assert manager.get_nav_width() == 48

        # 中大屏幕: 64px
        manager.update_window_size(1440, 900)
        assert manager.get_nav_width() == 64

        manager.update_window_size(1920, 1080)
        assert manager.get_nav_width() == 64

    def test_card_padding_responsive(self):
        """测试卡片内边距响应式调整"""
        manager = ResponsiveManager()

        manager.update_window_size(800, 600)  # xs
        assert manager.get_card_padding() == 12

        manager.update_window_size(1024, 768)  # sm
        assert manager.get_card_padding() == 16

        manager.update_window_size(1440, 900)  # md
        assert manager.get_card_padding() == 24

        manager.update_window_size(1600, 1000)  # lg
        assert manager.get_card_padding() == 32

        manager.update_window_size(3840, 2160)  # 2xl
        assert manager.get_card_padding() == 40

    def test_drop_zone_height_responsive(self):
        """测试拖放区域高度响应式调整"""
        manager = ResponsiveManager()

        manager.update_window_size(800, 600)  # xs
        assert manager.get_drop_zone_height() == 140

        manager.update_window_size(1024, 768)  # sm
        assert manager.get_drop_zone_height() == 160

        manager.update_window_size(1440, 900)  # md
        assert manager.get_drop_zone_height() == 180

        manager.update_window_size(3840, 2160)  # 2xl
        assert manager.get_drop_zone_height() == 240

    def test_font_scale_responsive(self):
        """测试字体缩放响应式调整"""
        manager = ResponsiveManager()

        manager.update_window_size(800, 600)  # xs
        assert manager.get_font_scale() == 0.85

        manager.update_window_size(1024, 768)  # sm
        assert manager.get_font_scale() == 0.95

        manager.update_window_size(1440, 900)  # md
        assert manager.get_font_scale() == 1.0

        manager.update_window_size(1920, 1080)  # xl
        assert manager.get_font_scale() == 1.1

        manager.update_window_size(3840, 2160)  # 2xl
        assert manager.get_font_scale() == 1.15

    def test_should_stack_cards(self):
        """测试卡片是否应该堆叠"""
        manager = ResponsiveManager()

        # 小屏幕应该堆叠
        manager.update_window_size(800, 600)  # xs
        assert manager.should_stack_cards() is True

        manager.update_window_size(1024, 768)  # sm
        assert manager.should_stack_cards() is True

        # 大屏幕应该并排
        manager.update_window_size(1440, 900)  # md
        assert manager.should_stack_cards() is False

        manager.update_window_size(1920, 1080)  # xl
        assert manager.should_stack_cards() is False

    def test_button_min_height_responsive(self):
        """测试按钮最小高度响应式调整"""
        manager = ResponsiveManager()

        manager.update_window_size(800, 600)  # xs
        assert manager.get_button_min_height() == 36

        manager.update_window_size(1024, 768)  # sm
        assert manager.get_button_min_height() == 40

        manager.update_window_size(1440, 900)  # md
        assert manager.get_button_min_height() == 44

        manager.update_window_size(3840, 2160)  # 2xl
        assert manager.get_button_min_height() == 52

    def test_breakpoint_changed_signal(self):
        """测试断点变化信号"""
        manager = ResponsiveManager()
        signal_received = []

        def on_breakpoint_changed(breakpoint):
            signal_received.append(breakpoint)

        manager.breakpoint_changed.connect(on_breakpoint_changed)

        # 从md改变到sm
        manager.update_window_size(1440, 900)  # md
        manager.update_window_size(1024, 768)  # sm

        assert 'sm' in signal_received

        # 从sm改变到md
        manager.update_window_size(1440, 900)  # md
        assert 'md' in signal_received

    def test_singleton_pattern(self):
        """测试单例模式"""
        manager1 = get_responsive_manager()
        manager2 = get_responsive_manager()

        assert manager1 is manager2


class TestNavigationRailResponsive:
    """测试导航栏响应式行为"""

    def test_nav_rail_width_updates(self, qapp):
        """测试导航栏宽度更新"""
        manager = get_responsive_manager()
        # 确保初始状态
        manager.update_window_size(1440, 900)
        nav_rail = NavigationRail()

        # 小屏幕
        manager.update_window_size(1024, 768)
        nav_rail.update_responsive_layout()
        assert nav_rail.width() == 48

        # 大屏幕
        manager.update_window_size(1440, 900)
        nav_rail.update_responsive_layout()
        assert nav_rail.width() == 64

    def test_nav_button_size_updates(self, qapp):
        """测试导航按钮尺寸更新"""
        manager = get_responsive_manager()
        # 确保初始状态
        manager.update_window_size(1440, 900)
        button = NavButton("🏠")

        # 小屏幕
        manager.update_window_size(1024, 768)
        button.update_responsive_size()
        size = button.size()
        assert size.width() == 40  # xs/sm 按钮尺寸
        assert size.height() == 40

        # 大屏幕 (xl breakpoint = 48px button)
        manager.update_window_size(1920, 1080)
        button.update_responsive_size()
        size = button.size()
        assert size.width() == 48  # xl 按钮尺寸
        assert size.height() == 48


class TestUploadCardResponsive:
    """测试上传卡片响应式行为"""

    def test_card_padding_updates(self, qapp):
        """测试卡片内边距更新"""
        manager = get_responsive_manager()
        # 确保初始状态
        manager.update_window_size(1440, 900)
        card = UploadCard()

        # 小屏幕
        manager.update_window_size(1024, 768)
        card.update_responsive_layout()
        # 验证布局的边距
        margins = card.layout().contentsMargins()
        assert margins.left() == 16  # sm padding

        # 大屏幕
        manager.update_window_size(1920, 1080)
        card.update_responsive_layout()
        margins = card.layout().contentsMargins()
        assert margins.left() == 32  # xl padding

    def test_drop_zone_height_updates(self, qapp):
        """测试拖放区域高度更新"""
        manager = get_responsive_manager()
        # 确保初始状态
        manager.update_window_size(1440, 900)
        card = UploadCard()

        # 小屏幕
        manager.update_window_size(1024, 768)
        card.update_responsive_layout()
        assert card.drop_zone.minimumHeight() == 160

        # 大屏幕
        manager.update_window_size(1920, 1080)
        card.update_responsive_layout()
        assert card.drop_zone.minimumHeight() == 220


class TestMainWindowResponsive:
    """测试主窗口响应式行为"""

    def test_window_resize_updates_manager(self, qapp):
        """测试窗口调整大小更新管理器"""
        manager = get_responsive_manager()
        # 重置状态
        manager.update_window_size(1440, 900)
        window = MainWindow()
        window.show()  # 需要显示窗口才能正确触发resize事件

        # 调整窗口大小
        window.resize(1024, 768)
        qapp.processEvents()

        assert manager.get_breakpoint() == 'sm'
        assert manager._window_width == 1024
        assert manager._window_height == 768

        window.close()

    def test_nav_rail_updates_on_resize(self, qapp):
        """测试导航栏在窗口调整大小时更新"""
        manager = get_responsive_manager()
        # 重置状态
        manager.update_window_size(1440, 900)
        window = MainWindow()
        window.show()

        # 小屏幕
        window.resize(1024, 768)
        qapp.processEvents()
        assert window.nav_rail.width() == 48

        # 大屏幕
        window.resize(1440, 900)
        qapp.processEvents()
        assert window.nav_rail.width() == 64

        window.close()

    def test_cards_stack_on_small_screens(self, qapp):
        """测试小屏幕上卡片堆叠"""
        manager = get_responsive_manager()
        # 重置状态
        manager.update_window_size(1440, 900)
        window = MainWindow()
        window.show()

        # 小屏幕
        window.resize(1024, 768)
        qapp.processEvents()

        assert manager.should_stack_cards() is True

        # 大屏幕
        window.resize(1440, 900)
        qapp.processEvents()

        assert manager.should_stack_cards() is False

        window.close()

    def test_minimum_window_size_enforced(self, qapp):
        """测试最小窗口尺寸约束"""
        window = MainWindow()
        min_size = window.minimumSize()

        assert min_size.width() == 1024
        assert min_size.height() == 768

    def test_window_scales_across_breakpoints(self, qapp):
        """测试窗口在不同断点间缩放"""
        manager = get_responsive_manager()
        # 重置状态
        manager.update_window_size(1440, 900)
        window = MainWindow()
        window.show()

        breakpoints = [
            (1024, 768, 'sm'),
            (1280, 800, 'md'),
            (1600, 1000, 'lg'),
            (1920, 1080, 'xl'),
            (2560, 1440, '2xl'),
        ]

        for width, height, expected_bp in breakpoints:
            window.resize(width, height)
            qapp.processEvents()

            assert manager.get_breakpoint() == expected_bp
            # 验证导航栏宽度
            if expected_bp in ['xs', 'sm']:
                assert window.nav_rail.width() == 48
            else:
                assert window.nav_rail.width() == 64

        window.close()


class TestAccessibility:
    """测试无障碍功能"""

    def test_nav_button_accessible_names(self, qapp):
        """测试导航按钮可访问名称"""
        nav_rail = NavigationRail()

        # 检查按钮是否有可访问名称
        for key, btn in nav_rail.nav_buttons.items():
            accessible_name = btn.accessibleName()
            assert accessible_name, f"Button {key} should have accessible name"

    def test_upload_card_accessible_descriptions(self, qapp):
        """测试上传卡片可访问描述"""
        card = UploadCard(
            card_type="source",
            title_en="SOURCE DOCUMENTS",
            title_cn="原典文献"
        )

        # 检查卡片是否有可访问描述
        accessible_desc = card.accessibleDescription()
        assert accessible_desc, "Card should have accessible description"

        # 检查拖放区域是否有可访问名称
        drop_zone_name = card.drop_zone.accessibleName()
        assert drop_zone_name, "Drop zone should have accessible name"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
