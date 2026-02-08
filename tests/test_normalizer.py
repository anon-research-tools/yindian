"""
文本规范化器测试
Tests for the normalizer module
"""
import os
import pytest

from core.normalizer import (
    TextNormalizer,
    VariantNormalizer,
    get_normalizer,
    normalize_text
)


class TestVariantNormalizer:
    """测试异体字规范化器"""

    def test_init(self):
        """测试初始化"""
        normalizer = VariantNormalizer()
        # 应该能够正常初始化，即使文件不存在
        assert normalizer is not None

    def test_normalize_char_unmapped(self):
        """测试未映射的字符"""
        normalizer = VariantNormalizer()
        # 未映射的字符应该返回原字符（或映射后的字符）
        result = normalizer.normalize_char("测")
        # 如果字符有异体字映射则返回标准字，否则返回原字符
        assert isinstance(result, str)
        assert len(result) == 1

    def test_normalize_text(self):
        """测试文本规范化"""
        normalizer = VariantNormalizer()
        text = "測試文本"
        result = normalizer.normalize_text(text)
        # 结果应该是字符串
        assert isinstance(result, str)
        assert len(result) == len(text)

    def test_get_variants(self):
        """测试获取异体字"""
        normalizer = VariantNormalizer()
        # 应该至少返回包含原字的列表
        variants = normalizer.get_variants("测")
        assert "测" in variants


class TestTextNormalizer:
    """测试文本规范化器"""

    @pytest.fixture
    def normalizer(self):
        """创建规范化器"""
        return TextNormalizer()

    def test_init(self, normalizer):
        """测试初始化"""
        assert normalizer is not None
        assert normalizer.variant_normalizer is not None

    def test_normalize_punctuation_chinese_comma(self, normalizer):
        """测试中文逗号规范化"""
        text = "你好，世界"
        result = normalizer.normalize_punctuation(text)
        assert result == "你好,世界"

    def test_normalize_punctuation_chinese_period(self, normalizer):
        """测试中文句号规范化"""
        text = "你好。世界"
        result = normalizer.normalize_punctuation(text)
        assert result == "你好.世界"

    def test_normalize_punctuation_chinese_colon(self, normalizer):
        """测试中文冒号规范化"""
        text = "子曰：学而时习之"
        result = normalizer.normalize_punctuation(text)
        assert result == "子曰:学而时习之"

    def test_normalize_punctuation_chinese_exclamation(self, normalizer):
        """测试中文感叹号规范化"""
        text = "不亦说乎！"
        result = normalizer.normalize_punctuation(text)
        assert result == "不亦说乎!"

    def test_normalize_punctuation_chinese_question(self, normalizer):
        """测试中文问号规范化"""
        text = "不亦乐乎？"
        result = normalizer.normalize_punctuation(text)
        assert result == "不亦乐乎?"

    def test_normalize_punctuation_chinese_quotes(self, normalizer):
        """测试中文引号规范化"""
        text = "「你好」『世界』"
        result = normalizer.normalize_punctuation(text)
        assert '"' in result

    def test_normalize_punctuation_fullwidth_space(self, normalizer):
        """测试全角空格规范化"""
        text = "你好　世界"  # 全角空格
        result = normalizer.normalize_punctuation(text)
        assert "　" not in result

    def test_remove_punctuation(self, normalizer):
        """测试移除标点"""
        text = "子曰：「學而時習之，不亦說乎？」"
        result = normalizer.remove_punctuation(text)
        assert "：" not in result
        assert "「" not in result
        assert "，" not in result
        assert "？" not in result
        assert "」" not in result
        # 应该只保留汉字
        assert "子曰" in result
        assert "學而時習之" in result

    def test_remove_punctuation_keep_chinese(self, normalizer):
        """测试移除标点保留中文"""
        text = "测试123abc，。！"
        result = normalizer.remove_punctuation(text)
        assert "测试" in result
        # 数字应该保留
        assert "123" in result
        # 英文字母应该被移除
        assert "abc" not in result

    def test_remove_whitespace(self, normalizer):
        """测试移除空白"""
        text = "你好 世界"
        result = normalizer.remove_whitespace(text)
        assert result == "你好世界"

    def test_remove_whitespace_multiple(self, normalizer):
        """测试移除多个空白"""
        text = "你好  世界   测试"
        result = normalizer.remove_whitespace(text)
        assert result == "你好世界测试"

    def test_remove_whitespace_newline(self, normalizer):
        """测试移除换行"""
        text = "你好\n世界"
        result = normalizer.remove_whitespace(text)
        assert result == "你好世界"

    def test_remove_whitespace_tab(self, normalizer):
        """测试移除制表符"""
        text = "你好\t世界"
        result = normalizer.remove_whitespace(text)
        assert result == "你好世界"

    def test_normalize_full_pipeline(self, normalizer):
        """测试完整规范化流程"""
        text = "測試 文本，內容。"
        result = normalizer.normalize(
            text,
            normalize_variants=True,
            normalize_punctuation=True,
            remove_whitespace=True
        )
        assert isinstance(result, str)
        # 空格应该被移除
        assert " " not in result

    def test_normalize_variants_only(self, normalizer):
        """测试仅规范化异体字"""
        text = "測試文本"
        result = normalizer.normalize(
            text,
            normalize_variants=True,
            normalize_punctuation=False,
            remove_whitespace=False
        )
        assert isinstance(result, str)

    def test_normalize_punctuation_only(self, normalizer):
        """测试仅规范化标点"""
        text = "你好，世界！"
        result = normalizer.normalize(
            text,
            normalize_variants=False,
            normalize_punctuation=True,
            remove_whitespace=False
        )
        assert result == "你好,世界!"

    def test_normalize_for_search(self, normalizer):
        """测试搜索规范化"""
        text = "子曰：「學而時習之，不亦說乎？」"
        result = normalizer.normalize_for_search(text)
        # 应该只保留汉字
        assert "：" not in result
        assert "「" not in result
        assert "，" not in result


class TestGlobalNormalizer:
    """测试全局规范化器"""

    def test_get_normalizer(self):
        """测试获取全局规范化器"""
        normalizer1 = get_normalizer()
        normalizer2 = get_normalizer()
        # 应该是同一个实例
        assert normalizer1 is normalizer2

    def test_normalize_text_function(self):
        """测试便捷函数"""
        text = "測試文本"
        result = normalize_text(text)
        assert isinstance(result, str)

    def test_normalize_text_for_search(self):
        """测试搜索模式便捷函数"""
        text = "子曰：「學而時習之」"
        result = normalize_text(text, for_search=True)
        # 应该移除标点
        assert "：" not in result
        assert "「" not in result


class TestNormalizerEdgeCases:
    """边界情况测试"""

    @pytest.fixture
    def normalizer(self):
        """创建规范化器"""
        return TextNormalizer()

    def test_empty_string(self, normalizer):
        """测试空字符串"""
        result = normalizer.normalize("")
        assert result == ""

    def test_only_punctuation(self, normalizer):
        """测试仅包含标点"""
        text = "，。：！？"
        result = normalizer.remove_punctuation(text)
        assert result == ""

    def test_only_whitespace(self, normalizer):
        """测试仅包含空白"""
        text = "   \t\n   "
        result = normalizer.remove_whitespace(text)
        assert result == ""

    def test_mixed_content(self, normalizer):
        """测试混合内容"""
        text = "子曰123abc：「學而」"
        result = normalizer.remove_punctuation(text)
        assert "子曰" in result
        assert "123" in result
        assert "學而" in result

    def test_unicode_characters(self, normalizer):
        """测试Unicode字符"""
        text = "測試\u3000文本"  # 中文空格
        result = normalizer.normalize_punctuation(text)
        assert "\u3000" not in result

    def test_rare_chinese_characters(self, normalizer):
        """测试生僻字"""
        # CJK扩展B区字符
        text = "测试生僻字"
        result = normalizer.normalize(text)
        assert isinstance(result, str)
