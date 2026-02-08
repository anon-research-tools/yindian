"""
智能OCR策略
- 跳过空白页、封面页
- 检测图片质量
- 计算页面哈希用于缓存
"""
import os
import hashlib
from typing import Tuple, Optional

import numpy as np
from PIL import Image


class SmartOCRStrategy:
    """智能OCR策略"""

    # 阈值配置
    BLANK_PAGE_VARIANCE_THRESHOLD = 100  # 像素方差低于此值视为空白页
    LOW_CONTENT_RATIO_THRESHOLD = 0.02   # 文字区域占比低于2%视为空白/封面
    HIGH_CONTENT_RATIO_THRESHOLD = 0.30  # 文字区域占比高于30%视为正常页面
    CLARITY_THRESHOLD = 500              # 清晰度高于此值使用快速模式

    def should_skip_page(self, image_path: str) -> Tuple[bool, Optional[str]]:
        """
        判断是否跳过该页

        Args:
            image_path: 图片路径

        Returns:
            (should_skip, reason): 是否跳过及原因
        """
        try:
            img = Image.open(image_path)
            gray = np.array(img.convert('L'))

            # 1. 空白页检测：像素方差过低
            variance = np.var(gray)
            if variance < self.BLANK_PAGE_VARIANCE_THRESHOLD:
                return True, "空白页（像素方差过低）"

            # 2. 使用简单的阈值分割检测内容
            # 古籍通常是深色文字在浅色背景上
            # 统计深色像素（可能是文字）的比例
            threshold = np.mean(gray) - np.std(gray) * 0.5
            dark_pixels = gray < threshold
            content_ratio = np.mean(dark_pixels)

            if content_ratio < self.LOW_CONTENT_RATIO_THRESHOLD:
                return True, "内容过少（可能是空白页）"

            return False, None

        except Exception as e:
            # 出错时不跳过，让OCR正常处理
            return False, None

    def get_ocr_mode(self, image_path: str) -> str:
        """
        根据图片质量选择OCR模式

        Args:
            image_path: 图片路径

        Returns:
            "fast" 或 "accurate"
        """
        try:
            img = Image.open(image_path)
            gray = np.array(img.convert('L'))

            # 使用简单的边缘检测计算清晰度
            # 通过计算相邻像素差值的方差来估计清晰度
            dx = np.diff(gray.astype(float), axis=1)
            dy = np.diff(gray.astype(float), axis=0)
            clarity = np.var(dx) + np.var(dy)

            return "fast" if clarity > self.CLARITY_THRESHOLD else "accurate"

        except Exception:
            return "accurate"  # 默认使用精确模式

    def calculate_page_hash(self, image_path: str) -> str:
        """
        计算页面哈希用于缓存

        Args:
            image_path: 图片路径

        Returns:
            MD5哈希值
        """
        with open(image_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()

    def estimate_text_density(self, image_path: str) -> float:
        """
        估计文字密度

        Args:
            image_path: 图片路径

        Returns:
            文字密度（0-1之间）
        """
        try:
            img = Image.open(image_path)
            gray = np.array(img.convert('L'))

            # 计算深色像素比例
            threshold = np.mean(gray) - np.std(gray) * 0.5
            dark_pixels = gray < threshold

            return float(np.mean(dark_pixels))

        except Exception:
            return 0.5  # 默认中等密度

    def analyze_page(self, image_path: str) -> dict:
        """
        分析页面特征

        Args:
            image_path: 图片路径

        Returns:
            页面特征字典
        """
        try:
            img = Image.open(image_path)
            gray = np.array(img.convert('L'))

            # 基本统计
            variance = float(np.var(gray))
            mean_val = float(np.mean(gray))
            std_val = float(np.std(gray))

            # 内容检测
            threshold = mean_val - std_val * 0.5
            dark_pixels = gray < threshold
            content_ratio = float(np.mean(dark_pixels))

            # 清晰度
            dx = np.diff(gray.astype(float), axis=1)
            dy = np.diff(gray.astype(float), axis=0)
            clarity = float(np.var(dx) + np.var(dy))

            # 判断页面类型
            should_skip, skip_reason = self.should_skip_page(image_path)

            if should_skip:
                page_type = "blank" if "空白" in (skip_reason or "") else "cover"
            elif content_ratio > self.HIGH_CONTENT_RATIO_THRESHOLD:
                page_type = "dense_text"
            elif content_ratio > self.LOW_CONTENT_RATIO_THRESHOLD:
                page_type = "normal_text"
            else:
                page_type = "sparse_text"

            return {
                "variance": variance,
                "mean": mean_val,
                "std": std_val,
                "content_ratio": content_ratio,
                "clarity": clarity,
                "page_type": page_type,
                "should_skip": should_skip,
                "skip_reason": skip_reason,
                "recommended_mode": self.get_ocr_mode(image_path),
            }

        except Exception as e:
            return {
                "error": str(e),
                "should_skip": False,
                "recommended_mode": "accurate",
            }
