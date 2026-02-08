"""
Responsive Style Manager - Japanese-Swiss Design System
响应式样式管理器

提供跨分辨率的动态样式计算和布局断点管理。
支持从 1024×768 (最小) 到 4K (3840×2160) 的所有分辨率。

Breakpoints:
    - xs: < 1024px  (小窗口 - 收缩布局)
    - sm: 1024-1279px (标准笔记本)
    - md: 1280-1599px (标准桌面)
    - lg: 1600-1919px (大屏幕)
    - xl: 1920-2559px (Full HD)
    - 2xl: ≥ 2560px (2K/4K)
"""
from typing import Dict, Any, Literal
from PyQt6.QtCore import QObject, pyqtSignal


BreakpointName = Literal['xs', 'sm', 'md', 'lg', 'xl', '2xl']


class ResponsiveManager(QObject):
    """
    响应式管理器

    管理窗口尺寸变化,计算当前断点,提供响应式样式值。
    """

    breakpoint_changed = pyqtSignal(str)  # 当断点改变时触发

    # 断点定义 (像素)
    BREAKPOINTS: Dict[BreakpointName, Dict[str, int]] = {
        'xs': {'min': 0, 'max': 1023},
        'sm': {'min': 1024, 'max': 1279},
        'md': {'min': 1280, 'max': 1599},
        'lg': {'min': 1600, 'max': 1919},
        'xl': {'min': 1920, 'max': 2559},
        '2xl': {'min': 2560, 'max': 999999}
    }

    def __init__(self):
        super().__init__()
        self._current_breakpoint: BreakpointName = 'md'
        self._window_width: int = 1440
        self._window_height: int = 900

    def update_window_size(self, width: int, height: int) -> None:
        """
        更新窗口尺寸并重新计算断点

        Args:
            width: 窗口宽度(像素)
            height: 窗口高度(像素)
        """
        self._window_width = width
        self._window_height = height

        # 计算新断点
        old_breakpoint = self._current_breakpoint
        new_breakpoint = self._calculate_breakpoint(width)

        if old_breakpoint != new_breakpoint:
            self._current_breakpoint = new_breakpoint
            self.breakpoint_changed.emit(new_breakpoint)

    def _calculate_breakpoint(self, width: int) -> BreakpointName:
        """根据宽度计算断点"""
        for name, range_dict in self.BREAKPOINTS.items():
            if range_dict['min'] <= width <= range_dict['max']:
                return name
        return 'md'  # 默认

    def get_breakpoint(self) -> BreakpointName:
        """获取当前断点"""
        return self._current_breakpoint

    def is_breakpoint(self, name: BreakpointName) -> bool:
        """检查是否为指定断点"""
        return self._current_breakpoint == name

    def is_mobile(self) -> bool:
        """是否为小屏幕(xs)"""
        return self._current_breakpoint == 'xs'

    def is_desktop(self) -> bool:
        """是否为桌面尺寸(md及以上)"""
        return self._current_breakpoint in ['md', 'lg', 'xl', '2xl']

    # ============ 动态样式计算 ============

    def get_nav_width(self) -> int:
        """
        计算导航栏宽度

        Returns:
            导航栏宽度(像素)
        """
        return 56  # macOS frosted glass style - fixed width

    def get_card_padding(self) -> int:
        """
        计算卡片内边距 - 優化後增加呼吸空間

        Returns:
            内边距(像素)
        """
        padding_map = {
            'xs': 16,
            'sm': 20,
            'md': 28,
            'lg': 32,
            'xl': 36,
            '2xl': 40
        }
        return padding_map.get(self._current_breakpoint, 28)

    def get_content_padding(self) -> int:
        """
        计算主内容区域内边距

        Returns:
            内边距(像素)
        """
        padding_map = {
            'xs': 16,
            'sm': 24,
            'md': 32,
            'lg': 48,
            'xl': 48,
            '2xl': 64
        }
        return padding_map.get(self._current_breakpoint, 32)

    def get_font_scale(self) -> float:
        """
        计算字体缩放比例

        Returns:
            缩放比例(1.0 = 100%)
        """
        scale_map = {
            'xs': 0.85,   # 小屏幕缩小15%
            'sm': 0.95,   # 标准笔记本缩小5%
            'md': 1.0,    # 标准大小
            'lg': 1.05,   # 大屏幕放大5%
            'xl': 1.1,    # Full HD放大10%
            '2xl': 1.15   # 2K/4K放大15%
        }
        return scale_map.get(self._current_breakpoint, 1.0)

    def get_gap_size(self, base_size: int = 16) -> int:
        """
        计算间距大小

        Args:
            base_size: 基础间距(像素)

        Returns:
            调整后的间距(像素)
        """
        scale_map = {
            'xs': 0.75,
            'sm': 0.9,
            'md': 1.0,
            'lg': 1.15,
            'xl': 1.3,
            '2xl': 1.6
        }
        scale = scale_map.get(self._current_breakpoint, 1.0)
        return int(base_size * scale)

    def get_upload_card_width(self, container_width: int) -> int:
        """
        计算上传卡片宽度

        Args:
            container_width: 容器宽度(像素)

        Returns:
            卡片宽度(像素)
        """
        if self._current_breakpoint in ['xs', 'sm']:
            # 小屏幕: 占满宽度(减去边距)
            padding = self.get_content_padding()
            return container_width - padding * 2
        else:
            # 大屏幕: 固定宽度或按比例
            # 双卡片并排,每个占约40%宽度
            padding = self.get_content_padding()
            gap = self.get_gap_size(24)
            available = container_width - padding * 2 - gap
            return available // 2

    def get_drop_zone_height(self) -> int:
        """
        计算拖放区域高度 - 優化後更寬敞

        Returns:
            高度(像素)
        """
        height_map = {
            'xs': 180,
            'sm': 200,
            'md': 220,
            'lg': 240,
            'xl': 260,
            '2xl': 280
        }
        return height_map.get(self._current_breakpoint, 220)

    def should_stack_cards(self) -> bool:
        """
        是否应该堆叠卡片(单列布局)

        Returns:
            True 表示堆叠,False 表示并排
        """
        return self._current_breakpoint in ['xs', 'sm']

    def get_button_min_height(self) -> int:
        """
        计算按钮最小高度

        Returns:
            最小高度(像素)
        """
        height_map = {
            'xs': 36,
            'sm': 40,
            'md': 44,
            'lg': 48,
            'xl': 48,
            '2xl': 52
        }
        return height_map.get(self._current_breakpoint, 44)

    def get_icon_size(self, base_size: int = 24) -> int:
        """
        计算图标大小

        Args:
            base_size: 基础大小(像素)

        Returns:
            调整后的大小(像素)
        """
        scale = self.get_font_scale()
        return int(base_size * scale)

    # ============ 样式字符串生成 ============

    def get_responsive_stylesheet(self, base_styles: Dict[str, Any]) -> str:
        """
        根据当前断点生成响应式样式表

        Args:
            base_styles: 基础样式定义

        Returns:
            CSS样式字符串
        """
        # 简化版实现,实际项目可扩展
        return ""

    # ============ 窗口尺寸约束 ============

    @staticmethod
    def get_minimum_window_size() -> tuple[int, int]:
        """
        获取窗口最小尺寸

        Returns:
            (宽度, 高度) 元组
        """
        return (1024, 768)

    @staticmethod
    def get_default_window_size() -> tuple[int, int]:
        """
        获取窗口默认尺寸 - 根据屏幕可用区域自适应

        占屏幕可用区域的 85%，上限 1440x900。

        Returns:
            (宽度, 高度) 元组
        """
        try:
            from PyQt6.QtWidgets import QApplication
            screen = QApplication.primaryScreen()
            if screen:
                avail = screen.availableGeometry()
                w = min(int(avail.width() * 0.85), 1440)
                h = min(int(avail.height() * 0.85), 900)
                # 确保不低于最小尺寸
                w = max(w, 1024)
                h = max(h, 768)
                return (w, h)
        except Exception:
            pass
        return (1440, 900)

    @staticmethod
    def get_maximum_window_size() -> tuple[int, int]:
        """
        获取窗口最大尺寸(建议值)

        Returns:
            (宽度, 高度) 元组
        """
        return (3840, 2160)  # 4K


# 全局单例
_responsive_manager: ResponsiveManager | None = None


def get_responsive_manager() -> ResponsiveManager:
    """
    获取全局响应式管理器实例

    Returns:
        响应式管理器单例
    """
    global _responsive_manager
    if _responsive_manager is None:
        _responsive_manager = ResponsiveManager()
    return _responsive_manager
