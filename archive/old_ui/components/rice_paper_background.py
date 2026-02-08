"""
宣紙紋理背景組件
Rice Paper Texture Background Component

為應用提供宣紙質感的背景效果，包括：
- 細微的纖維紋理
- 淡淡的米黃色基調
- 可選的水墨暈染裝飾
"""
import math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import (
    QPainter, QColor, QBrush, QPen, 
    QLinearGradient, QRadialGradient,
    QImage, qRgb, qRgba
)

from ui.styles.theme_manager import ThemeManager


class RicePaperBackground(QWidget):
    """
    宣紙紋理背景組件
    
    使用程序生成的紋理模擬宣紙效果，無需外部圖片資源。
    """
    
    def __init__(self, parent=None, with_ink_wash: bool = True):
        """
        初始化宣紙背景
        
        Args:
            parent: 父組件
            with_ink_wash: 是否顯示水墨裝飾
        """
        super().__init__(parent)
        self.with_ink_wash = with_ink_wash
        self.theme = ThemeManager()
        
        # 啟用透明背景
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        
        # 預生成噪點紋理
        self._noise_texture = None
        self._texture_size = (256, 256)
        
    def _generate_noise_texture(self) -> QImage:
        """生成細微噪點紋理（模擬宣紙纖維）"""
        if self._noise_texture is not None:
            return self._noise_texture
            
        width, height = self._texture_size
        image = QImage(width, height, QImage.Format.Format_ARGB32)
        
        # 基礎顏色（接近透明）
        base_alpha = 8
        
        for y in range(height):
            for x in range(width):
                # 使用簡單的隨機噪點
                import random
                random.seed(x * 374761 + y * 668265)  # 偽隨機，保持一致性
                
                # 纖維狀紋理（水平方向優先）
                fiber = random.random()
                if fiber > 0.97:  # 3% 的纖維點
                    gray = random.randint(180, 220)
                    alpha = random.randint(10, 25)
                    image.setPixel(x, y, qRgba(gray, gray, gray, alpha))
                elif fiber > 0.85:  # 背景噪點
                    gray = random.randint(240, 250)
                    alpha = random.randint(3, 8)
                    image.setPixel(x, y, qRgba(gray, gray, gray, alpha))
                else:
                    image.setPixel(x, y, qRgba(255, 255, 255, 0))
        
        self._noise_texture = image
        return image
        
    def paintEvent(self, event):
        """繪製宣紙背景"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        c = self.theme.colors
        
        # 1. 基礎背景色（宣紙米白）
        painter.fillRect(self.rect(), QColor(c['bg-main']))
        
        # 2. 繪製纖維紋理
        noise = self._generate_noise_texture()
        # 平鋪紋理
        for x in range(0, self.width(), self._texture_size[0]):
            for y in range(0, self.height(), self._texture_size[1]):
                painter.drawImage(x, y, noise)
        
        # 3. 水墨暈染裝飾（可選）
        if self.with_ink_wash:
            self._paint_ink_wash(painter, c)
        
        # 4. 邊緣微暈染（增加層次感）
        self._paint_edge_gradient(painter, c)
        
        painter.end()
    
    def _paint_ink_wash(self, painter: QPainter, colors: dict):
        """繪製水墨暈染裝飾"""
        width = self.width()
        height = self.height()
        
        # 左上角淡墨點
        gradient1 = QRadialGradient(0, 0, min(width, height) * 0.4)
        gradient1.setColorAt(0, QColor(125, 185, 222, 8))   # 天青淡暈
        gradient1.setColorAt(0.5, QColor(125, 185, 222, 3))
        gradient1.setColorAt(1, QColor(125, 185, 222, 0))
        painter.fillRect(QRectF(0, 0, width * 0.5, height * 0.5), gradient1)
        
        # 右下角淡墨點
        gradient2 = QRadialGradient(width, height, min(width, height) * 0.3)
        gradient2.setColorAt(0, QColor(93, 78, 55, 6))      # 竹簡棕淡暈
        gradient2.setColorAt(0.6, QColor(93, 78, 55, 2))
        gradient2.setColorAt(1, QColor(93, 78, 55, 0))
        painter.fillRect(QRectF(width * 0.5, height * 0.5, width * 0.5, height * 0.5), gradient2)
        
        # 中央上方淡金點綴
        gradient3 = QRadialGradient(width * 0.5, height * 0.3, width * 0.2)
        gradient3.setColorAt(0, QColor(212, 175, 55, 5))    # 金箔淡暈
        gradient3.setColorAt(1, QColor(212, 175, 55, 0))
        painter.fillRect(QRectF(width * 0.3, height * 0.1, width * 0.4, height * 0.4), gradient3)
    
    def _paint_edge_gradient(self, painter: QPainter, colors: dict):
        """繪製邊緣漸變"""
        width = self.width()
        height = self.height()
        
        # 頂部微暗（模擬書頁頂部陰影）
        top_gradient = QLinearGradient(0, 0, 0, 60)
        top_gradient.setColorAt(0, QColor(44, 62, 80, 5))
        top_gradient.setColorAt(1, QColor(44, 62, 80, 0))
        painter.fillRect(QRectF(0, 0, width, 60), top_gradient)
        
        # 左側微暗
        left_gradient = QLinearGradient(0, 0, 40, 0)
        left_gradient.setColorAt(0, QColor(44, 62, 80, 3))
        left_gradient.setColorAt(1, QColor(44, 62, 80, 0))
        painter.fillRect(QRectF(0, 0, 40, height), left_gradient)


class InkWashEffect(QWidget):
    """
    水墨暈染效果組件
    
    可用於按鈕懸停、卡片背景等場景
    """
    
    def __init__(self, parent=None, color: str = 'qing', intensity: float = 0.5):
        """
        初始化水墨效果
        
        Args:
            parent: 父組件
            color: 水墨顏色 ('qing'天青, 'ink'墨色, 'zhusha'硃砂, 'gold'金)
            intensity: 強度 (0.0 - 1.0)
        """
        super().__init__(parent)
        self.color_key = color
        self.intensity = intensity
        self.theme = ThemeManager()
        
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        
    def paintEvent(self, event):
        """繪製水墨暈染"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        c = self.theme.colors
        
        # 根據顏色鍵選擇顏色
        color_map = {
            'qing': (125, 185, 222),
            'ink': (44, 62, 80),
            'zhusha': (201, 55, 86),
            'gold': (212, 175, 55),
        }
        
        r, g, b = color_map.get(self.color_key, (125, 185, 222))
        alpha = int(30 * self.intensity)
        
        # 創建徑向漸變
        cx, cy = self.width() // 2, self.height() // 2
        radius = max(self.width(), self.height()) * 0.6
        
        gradient = QRadialGradient(cx, cy, radius)
        gradient.setColorAt(0, QColor(r, g, b, alpha))
        gradient.setColorAt(0.5, QColor(r, g, b, alpha // 2))
        gradient.setColorAt(1, QColor(r, g, b, 0))
        
        painter.fillRect(self.rect(), gradient)
        painter.end()


class SealsDecoration(QWidget):
    """
    篆刻印章裝飾組件
    
    在界面角落繪製傳統篆刻印章效果
    """
    
    SEAL_CHARS = {
        'yindian': '引典',
        'complete': '完成',
        'verified': '已核',
        'success': '大吉',
    }
    
    def __init__(self, seal_type: str = 'yindian', parent=None):
        """
        初始化印章裝飾
        
        Args:
            seal_type: 印章類型 ('yindian', 'complete', 'verified', 'success')
            parent: 父組件
        """
        super().__init__(parent)
        self.seal_type = seal_type
        self.theme = ThemeManager()
        
        self.setFixedSize(64, 64)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        
    def paintEvent(self, event):
        """繪製印章"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        c = self.theme.colors
        
        # 印章顏色（硃砂紅）
        seal_color = QColor(c['song-zhusha'])
        
        # 外框（正方形）
        pen = QPen(seal_color)
        pen.setWidth(3)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        margin = 4
        rect = self.rect().adjusted(margin, margin, -margin, -margin)
        painter.drawRect(rect)
        
        # 內框
        inner_margin = 8
        inner_rect = rect.adjusted(inner_margin, inner_margin, -inner_margin, -inner_margin)
        pen.setWidth(1)
        painter.setPen(pen)
        painter.drawRect(inner_rect)
        
        # 文字
        text = self.SEAL_CHARS.get(self.seal_type, '引典')
        painter.setPen(seal_color)
        
        # 使用粗體字體
        font = painter.font()
        font.setPointSize(16)
        font.setBold(True)
        font.setFamilies(["Noto Serif SC", "Songti SC", "SimSun", "serif"])
        painter.setFont(font)
        
        # 繪製文字（直排）
        if len(text) == 2:
            # 兩個字，上下排列
            painter.drawText(inner_rect.left() + 8, inner_rect.top() + 22, text[0])
            painter.drawText(inner_rect.left() + 8, inner_rect.top() + 42, text[1])
        
        painter.end()
