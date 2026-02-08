"""
图像预处理模块
用于提升古籍OCR识别质量
"""
import os
from typing import Tuple, Optional
from .logging_config import get_logger

logger = get_logger("image_preprocessor")

# Try to import optional dependencies
try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("opencv-python 未安装，图像预处理功能不可用")


class ImagePreprocessor:
    """图像预处理器"""

    def __init__(
        self,
        denoise: bool = True,
        binarize: bool = True,
        deskew: bool = False,
        contrast_enhance: bool = True
    ):
        """
        Args:
            denoise: 是否去噪
            binarize: 是否二值化
            deskew: 是否倾斜校正
            contrast_enhance: 是否对比度增强
        """
        self.denoise = denoise
        self.binarize = binarize
        self.deskew = deskew
        self.contrast_enhance = contrast_enhance

    @property
    def is_available(self) -> bool:
        """检查预处理功能是否可用"""
        return CV2_AVAILABLE

    def process(self, image_path: str, output_path: str = None) -> str:
        """
        预处理图像

        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径（可选，默认覆盖原文件）

        Returns:
            处理后的图像路径
        """
        if not CV2_AVAILABLE:
            logger.warning("OpenCV不可用，跳过预处理")
            return image_path

        output_path = output_path or image_path

        # Read image
        img = cv2.imread(image_path)
        if img is None:
            logger.error(f"无法读取图像: {image_path}")
            return image_path

        # Convert to grayscale
        if len(img.shape) == 3:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            gray = img

        # Apply preprocessing steps
        processed = gray

        if self.contrast_enhance:
            processed = self._enhance_contrast(processed)

        if self.denoise:
            processed = self._denoise(processed)

        if self.deskew:
            processed = self._deskew(processed)

        if self.binarize:
            processed = self._binarize(processed)

        # Save
        cv2.imwrite(output_path, processed)
        logger.debug(f"预处理完成: {output_path}")

        return output_path

    def _enhance_contrast(self, img: "np.ndarray") -> "np.ndarray":
        """CLAHE对比度增强"""
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(img)

    def _denoise(self, img: "np.ndarray") -> "np.ndarray":
        """去噪处理"""
        return cv2.fastNlMeansDenoising(img, None, h=10, templateWindowSize=7, searchWindowSize=21)

    def _binarize(self, img: "np.ndarray") -> "np.ndarray":
        """自适应二值化"""
        return cv2.adaptiveThreshold(
            img, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            blockSize=11,
            C=2
        )

    def _deskew(self, img: "np.ndarray") -> "np.ndarray":
        """倾斜校正"""
        # Find text angle using Hough transform
        coords = np.column_stack(np.where(img < 128))
        if len(coords) < 100:
            return img

        angle = cv2.minAreaRect(coords)[-1]

        if angle < -45:
            angle = 90 + angle

        # Only correct if angle is significant
        if abs(angle) > 0.5 and abs(angle) < 15:
            (h, w) = img.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(
                img, M, (w, h),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )
            return rotated

        return img


def preprocess_image(
    image_path: str,
    output_path: str = None,
    denoise: bool = True,
    binarize: bool = True,
    deskew: bool = False
) -> str:
    """
    便捷函数：预处理单张图像
    """
    preprocessor = ImagePreprocessor(
        denoise=denoise,
        binarize=binarize,
        deskew=deskew
    )
    return preprocessor.process(image_path, output_path)
