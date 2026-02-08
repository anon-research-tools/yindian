"""
文本规范化模块
处理异体字转换、标点统一等
复用自原项目 src/normalize/normalizer.py
"""
import os
import re
from typing import Dict, List, Optional, Set

from .logging_config import get_logger

logger = get_logger("normalizer")


# 默认异体字表路径
DEFAULT_VARIANT_FILE: str = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data", "variants.txt"
)


class VariantNormalizer:
    """异体字规范化器"""

    variant_file: str
    variant_to_standard: Dict[str, str]
    standard_chars: Set[str]

    def __init__(self, variant_file: Optional[str] = None) -> None:
        """
        初始化异体字规范化器

        Args:
            variant_file: 异体字表文件路径
        """
        self.variant_file = variant_file or DEFAULT_VARIANT_FILE
        self.variant_to_standard = {}
        self.standard_chars = set()

        self._load_variant_table()

    def _load_variant_table(self) -> None:
        """加载异体字表"""
        if not os.path.exists(self.variant_file):
            logger.warning(f"异体字表文件不存在: {self.variant_file}")
            return

        with open(self.variant_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                # 格式：每行第一个字是正字，后面是异体字
                chars: List[str] = list(line)
                if len(chars) < 2:
                    continue

                standard: str = chars[0]
                self.standard_chars.add(standard)

                for variant in chars[1:]:
                    if variant != standard:
                        self.variant_to_standard[variant] = standard

        logger.info(f"异体字表加载完成: {len(self.standard_chars)} 个正字, "
                    f"{len(self.variant_to_standard)} 个映射")

    def normalize_char(self, char: str) -> str:
        """规范化单个字符"""
        return self.variant_to_standard.get(char, char)

    def normalize_text(self, text: str) -> str:
        """规范化文本中的异体字"""
        result: List[str] = []
        for char in text:
            result.append(self.normalize_char(char))
        return ''.join(result)

    def get_variants(self, standard_char: str) -> List[str]:
        """获取某个正字的所有异体字"""
        variants: List[str] = [standard_char]
        for variant, std in self.variant_to_standard.items():
            if std == standard_char:
                variants.append(variant)
        return variants


class TextNormalizer:
    """文本规范化器"""

    variant_normalizer: VariantNormalizer
    punctuation_map: Dict[str, str]

    def __init__(self, variant_file: Optional[str] = None) -> None:
        """
        初始化文本规范化器

        Args:
            variant_file: 异体字表文件路径
        """
        self.variant_normalizer = VariantNormalizer(variant_file)

        # 标点符号映射（繁体/全角 -> 简化）
        self.punctuation_map = {
            '，': ',',
            '。': '.',
            '：': ':',
            '；': ';',
            '！': '!',
            '？': '?',
            '「': '"',
            '」': '"',
            '『': '"',
            '』': '"',
            '【': '[',
            '】': ']',
            '（': '(',
            '）': ')',
            '　': ' ',  # 全角空格
            '\u3000': ' ',  # 中文空格
            '、': ',',
            '·': '.',
        }

    def normalize_variants(self, text: str) -> str:
        """规范化异体字"""
        return self.variant_normalizer.normalize_text(text)

    def normalize_punctuation(self, text: str) -> str:
        """统一标点符号"""
        for old, new in self.punctuation_map.items():
            text = text.replace(old, new)
        return text

    def remove_punctuation(self, text: str) -> str:
        """移除所有标点符号（用于匹配）"""
        # 保留中文字符、数字
        return re.sub(r'[^\u4e00-\u9fff\u3400-\u4dbf\U00020000-\U0002a6df0-9]', '', text)

    def remove_whitespace(self, text: str) -> str:
        """移除所有空白字符"""
        return re.sub(r'\s+', '', text)

    def normalize(
        self,
        text: str,
        normalize_variants: bool = True,
        normalize_punctuation: bool = True,
        remove_whitespace: bool = False
    ) -> str:
        """
        完整规范化流程

        Args:
            text: 输入文本
            normalize_variants: 是否规范化异体字
            normalize_punctuation: 是否统一标点
            remove_whitespace: 是否移除空白

        Returns:
            规范化后的文本
        """
        if normalize_variants:
            text = self.normalize_variants(text)

        if normalize_punctuation:
            text = self.normalize_punctuation(text)

        if remove_whitespace:
            text = self.remove_whitespace(text)

        return text

    def normalize_for_search(self, text: str) -> str:
        """
        用于搜索的规范化（更激进）
        移除标点和空白，只保留汉字
        """
        text = self.normalize_variants(text)
        text = self.remove_punctuation(text)
        return text


# 全局实例（延迟初始化）
_normalizer: Optional[TextNormalizer] = None


def get_normalizer(variant_file: Optional[str] = None) -> TextNormalizer:
    """获取全局文本规范化器实例"""
    global _normalizer
    if _normalizer is None:
        _normalizer = TextNormalizer(variant_file)
    return _normalizer


def normalize_text(text: str, for_search: bool = False) -> str:
    """便捷函数：规范化文本"""
    normalizer: TextNormalizer = get_normalizer()
    if for_search:
        return normalizer.normalize_for_search(text)
    return normalizer.normalize(text)
