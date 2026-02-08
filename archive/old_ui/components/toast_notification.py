"""
Toast Notification Component - 非阻塞通知组件
替换 QMessageBox，提供优雅的非阻塞提示

Features:
    - 自动消失 (3-5秒)
    - 可堆叠多个通知
    - 4种类型: success/info/warning/error
    - 平滑动画 (淡入淡出+滑动)
    - 支持手动关闭

Usage:
    # 在主窗口中
    self.toast = ToastManager(self)
    self.toast.show("操作成功", type="success")
    self.toast.show("请注意", type="warning", duration=5000)
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QGraphicsDropShadowEffect, QApplication
)
from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve,
    QPoint, QRect
)
from PyQt6.QtGui import QColor, QFont

from ui.styles.theme_manager import ThemeManager


class ToastWidget(QWidget):
    """
    单个 Toast 通知组件
    
    Args:
        message: 显示的消息文本
        type: 通知类型 (success/info/warning/error)
        duration: 显示时长(毫秒),默认3000
        parent: 父窗口
    """
    
    # 类型配置
    TYPE_CONFIG = {
        'success': {
            'icon': '✓',
            'bg_color': '#DCFCE7',
            'border_color': '#22C55E',
            'text_color': '#166534',
            'icon_bg': '#22C55E'
        },
        'info': {
            'icon': 'ℹ',
            'bg_color': '#DBEAFE',
            'border_color': '#3B82F6',
            'text_color': '#1E40AF',
            'icon_bg': '#3B82F6'
        },
        'warning': {
            'icon': '⚠',
            'bg_color': '#FEF3C7',
            'border_color': '#F59E0B',
            'text_color': '#92400E',
            'icon_bg': '#F59E0B'
        },
        'error': {
            'icon': '✕',
            'bg_color': '#FEE2E2',
            'border_color': '#EF4444',
            'text_color': '#991B1B',
            'icon_bg': '#EF4444'
        }
    }
    
    def __init__(self, message: str, type: str = 'info', duration: int = 3000, parent=None):
        super().__init__(parent)
        
        self.message = message
        self.type = type if type in self.TYPE_CONFIG else 'info'
        self.duration = duration
        self._is_closing = False
        
        self._init_ui()
        self._setup_animations()
        self._setup_auto_close()
        
    def _init_ui(self):
        """初始化UI"""
        config = self.TYPE_CONFIG[self.type]
        
        # 窗口设置
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # 主布局
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # 图标
        icon_label = QLabel(config['icon'])
        icon_label.setStyleSheet(f"""
            QLabel {{
                background-color: {config['icon_bg']};
                color: white;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
                min-width: 24px;
                min-height: 24px;
                max-width: 24px;
                max-height: 24px;
                qproperty-alignment: AlignCenter;
            }}
        """)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        # 消息文本
        message_label = QLabel(self.message)
        message_label.setStyleSheet(f"""
            QLabel {{
                color: {config['text_color']};
                font-size: 14px;
                font-weight: 500;
                background: transparent;
            }}
        """)
        message_label.setWordWrap(True)
        message_label.setMaximumWidth(320)
        layout.addWidget(message_label, 1)
        
        # 关闭按钮
        close_btn = QLabel('✕')
        close_btn.setStyleSheet(f"""
            QLabel {{
                color: {config['text_color']};
                font-size: 16px;
                background: transparent;
                padding: 4px;
                border-radius: 4px;
            }}
            QLabel:hover {{
                background-color: rgba(0, 0, 0, 0.1);
            }}
        """)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.mousePressEvent = lambda e: self.close_toast()
        layout.addWidget(close_btn)
        
        # 应用样式
        self.setStyleSheet(f"""
            ToastWidget {{
                background-color: {config['bg_color']};
                border: 1px solid {config['border_color']};
                border-radius: 12px;
            }}
        """)
        
        # 调整大小
        self.adjustSize()
        
    def _setup_animations(self):
        """设置动画"""
        # 淡入动画
        self.opacity_anim = QPropertyAnimation(self, b"windowOpacity")
        self.opacity_anim.setDuration(300)
        self.opacity_anim.setStartValue(0.0)
        self.opacity_anim.setEndValue(1.0)
        self.opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # 滑入动画 (从右侧)
        self.slide_anim = QPropertyAnimation(self, b"pos")
        self.slide_anim.setDuration(300)
        self.slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
    def _setup_auto_close(self):
        """设置自动关闭"""
        self.close_timer = QTimer(self)
        self.close_timer.setSingleShot(True)
        self.close_timer.timeout.connect(self.close_toast)
        
    def showEvent(self, event):
        """显示时启动动画"""
        super().showEvent(event)
        
        # 开始淡入动画
        self.opacity_anim.start()
        
        # 开始滑入动画
        target_pos = self.pos()
        start_pos = QPoint(target_pos.x() + 50, target_pos.y())
        self.slide_anim.setStartValue(start_pos)
        self.slide_anim.setEndValue(target_pos)
        self.slide_anim.start()
        
        # 启动自动关闭计时器
        self.close_timer.start(self.duration)
        
    def enterEvent(self, event):
        """鼠标进入时暂停自动关闭"""
        super().enterEvent(event)
        if self.close_timer.isActive():
            self.close_timer.stop()
            
    def leaveEvent(self, event):
        """鼠标离开时恢复自动关闭"""
        super().leaveEvent(event)
        if not self._is_closing:
            self.close_timer.start(1000)  # 离开后1秒关闭
            
    def close_toast(self):
        """关闭Toast"""
        if self._is_closing:
            return
        self._is_closing = True
        
        # 停止计时器
        self.close_timer.stop()
        
        # 淡出动画
        self.opacity_anim.setDirection(QPropertyAnimation.Direction.Backward)
        self.opacity_anim.finished.connect(self._do_close)
        self.opacity_anim.start()
        
    def _do_close(self):
        """执行关闭"""
        self.close()
        self.deleteLater()


class ToastManager:
    """
    Toast 通知管理器
    
    管理多个 Toast 通知的显示位置和堆叠
    
    Usage:
        toast = ToastManager(parent_window)
        toast.show("操作成功", type="success")
        toast.show("请注意", type="warning")
    """
    
    # 间距配置
    MARGIN_RIGHT = 24
    MARGIN_BOTTOM = 24
    TOAST_SPACING = 12
    MAX_TOASTS = 5
    
    def __init__(self, parent=None):
        self.parent = parent
        self._toasts: list[ToastWidget] = []
        
    def show(self, message: str, type: str = 'info', duration: int = 3000):
        """
        显示 Toast 通知
        
        Args:
            message: 消息文本
            type: 通知类型 (success/info/warning/error)
            duration: 显示时长(毫秒)
        """
        # 如果 Toast 过多，移除最旧的一个
        if len(self._toasts) >= self.MAX_TOASTS:
            old_toast = self._toasts.pop(0)
            old_toast.close_toast()
            
        # 创建新 Toast
        toast = ToastWidget(message, type, duration)
        
        # 计算位置
        pos = self._calculate_position(len(self._toasts))
        toast.move(pos)
        
        # 连接关闭信号
        toast.destroyed.connect(lambda: self._on_toast_closed(toast))
        
        # 显示
        toast.show()
        self._toasts.append(toast)
        
    def _calculate_position(self, index: int) -> QPoint:
        """计算 Toast 位置"""
        if not self.parent:
            # 如果没有父窗口，使用屏幕中心
            screen = QApplication.primaryScreen().geometry()
            x = screen.center().x() - 150
            y = screen.center().y()
            return QPoint(x, y)
            
        # 获取父窗口几何信息
        parent_geo = self.parent.geometry()
        
        # 计算位置 (右下角)
        toast_width = 380
        toast_height = 60
        
        x = parent_geo.right() - toast_width - self.MARGIN_RIGHT
        y = parent_geo.bottom() - self.MARGIN_BOTTOM - (index * (toast_height + self.TOAST_SPACING))
        
        return QPoint(x, y)
        
    def _on_toast_closed(self, closed_toast: ToastWidget):
        """处理 Toast 关闭"""
        if closed_toast in self._toasts:
            index = self._toasts.index(closed_toast)
            self._toasts.remove(closed_toast)
            
            # 重新排列剩余的 Toast
            self._rearrange_toasts(index)
            
    def _rearrange_toasts(self, start_index: int):
        """重新排列 Toast 位置"""
        for i, toast in enumerate(self._toasts[start_index:], start=start_index):
            new_pos = self._calculate_position(i)
            
            # 使用动画移动
            anim = QPropertyAnimation(toast, b"pos")
            anim.setDuration(200)
            anim.setEndValue(new_pos)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start()
            
    def clear_all(self):
        """清除所有 Toast"""
        for toast in self._toasts[:]:
            toast.close_toast()
        self._toasts.clear()
        
    def success(self, message: str, duration: int = 3000):
        """显示成功通知"""
        self.show(message, 'success', duration)
        
    def info(self, message: str, duration: int = 3000):
        """显示信息通知"""
        self.show(message, 'info', duration)
        
    def warning(self, message: str, duration: int = 4000):
        """显示警告通知"""
        self.show(message, 'warning', duration)
        
    def error(self, message: str, duration: int = 5000):
        """显示错误通知"""
        self.show(message, 'error', duration)


# 便捷函数
def show_toast(parent, message: str, type: str = 'info', duration: int = 3000):
    """
    快速显示 Toast 通知
    
    Args:
        parent: 父窗口
        message: 消息文本
        type: 通知类型
        duration: 显示时长
    """
    if not hasattr(parent, '_toast_manager'):
        parent._toast_manager = ToastManager(parent)
    parent._toast_manager.show(message, type, duration)
