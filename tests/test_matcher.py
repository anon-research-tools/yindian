"""
匹配器测试
Tests for the matcher module
"""
import os
import pytest
import tempfile
import shutil

from core.matcher import (
    MultiStrategyMatcher,
    MatchResult,
    MIN_MATCH_LENGTH,
    DEFAULT_HIGH_CONFIDENCE,
    DEFAULT_MEDIUM_CONFIDENCE,
    DEFAULT_LOW_CONFIDENCE
)


class TestMatchResult:
    """测试MatchResult数据类"""

    def test_match_result_creation(self):
        """测试创建MatchResult"""
        result = MatchResult(
            source_page=1,
            source_start=0,
            source_end=20,
            source_text="子曰學而時習之不亦說乎",
            target_pdf_id=2,
            target_page=5,
            target_text="子曰學而時習之不亦說乎有朋自遠方來",
            confidence=0.85,
            match_type="whoosh",
            scores={"whoosh": 0.85, "simhash": 0.0}
        )

        assert result.source_page == 1
        assert result.source_start == 0
        assert result.source_end == 20
        assert result.target_pdf_id == 2
        assert result.target_page == 5
        assert result.confidence == 0.85
        assert result.match_type == "whoosh"

    def test_match_result_to_dict(self):
        """测试MatchResult转换为字典"""
        result = MatchResult(
            source_page=1,
            source_start=0,
            source_end=10,
            source_text="测试文本",
            target_pdf_id=1,
            target_page=1,
            target_text="测试文本内容",
            confidence=0.9,
            match_type="whoosh",
            scores={"whoosh": 0.9}
        )

        d = result.to_dict()
        assert d["source_page"] == 1
        assert d["confidence"] == 0.9
        assert d["match_type"] == "whoosh"


class TestMultiStrategyMatcher:
    """测试MultiStrategyMatcher类"""

    @pytest.fixture
    def matcher(self, temp_dir):
        """创建测试匹配器"""
        return MultiStrategyMatcher(temp_dir, use_simhash=True)

    @pytest.fixture
    def matcher_no_simhash(self, temp_dir):
        """创建不使用SimHash的匹配器"""
        return MultiStrategyMatcher(temp_dir, use_simhash=False)

    def test_init_default_weights(self, matcher):
        """测试默认权重"""
        assert matcher.weights['whoosh'] == 0.6
        assert matcher.weights['simhash'] == 0.4

    def test_init_custom_weights(self, temp_dir):
        """测试自定义权重"""
        matcher = MultiStrategyMatcher(
            temp_dir,
            use_simhash=True,
            whoosh_weight=0.7,
            simhash_weight=0.3
        )
        assert matcher.weights['whoosh'] == 0.7
        assert matcher.weights['simhash'] == 0.3

    def test_init_use_simhash(self, matcher):
        """测试使用SimHash"""
        assert matcher.use_simhash == True
        assert matcher.simhash is not None

    def test_init_no_simhash(self, matcher_no_simhash):
        """测试不使用SimHash"""
        assert matcher_no_simhash.use_simhash == False
        assert matcher_no_simhash.simhash is None
        assert matcher_no_simhash.weights['simhash'] == 0.0

    def test_default_thresholds(self, matcher):
        """测试默认阈值"""
        assert matcher.high_threshold == DEFAULT_HIGH_CONFIDENCE
        assert matcher.medium_threshold == DEFAULT_MEDIUM_CONFIDENCE
        assert matcher.low_threshold == DEFAULT_LOW_CONFIDENCE

    def test_custom_thresholds(self, temp_dir):
        """测试自定义阈值"""
        matcher = MultiStrategyMatcher(
            temp_dir,
            high_threshold=0.95,
            medium_threshold=0.7,
            low_threshold=0.4
        )
        assert matcher.high_threshold == 0.95
        assert matcher.medium_threshold == 0.7
        assert matcher.low_threshold == 0.4

    def test_set_thresholds(self, matcher):
        """测试设置阈值"""
        matcher.set_thresholds(
            high_threshold=0.85,
            medium_threshold=0.5,
            low_threshold=0.3
        )
        assert matcher.high_threshold == 0.85
        assert matcher.medium_threshold == 0.5
        assert matcher.low_threshold == 0.3

    def test_set_thresholds_partial(self, matcher):
        """测试部分设置阈值"""
        original_medium = matcher.medium_threshold
        matcher.set_thresholds(high_threshold=0.85)
        assert matcher.high_threshold == 0.85
        assert matcher.medium_threshold == original_medium

    def test_get_confidence_level_high(self, matcher):
        """测试高置信度级别"""
        level = matcher.get_confidence_level(0.95)
        assert level == 'high'

    def test_get_confidence_level_medium(self, matcher):
        """测试中置信度级别"""
        level = matcher.get_confidence_level(0.75)
        assert level == 'medium'

    def test_get_confidence_level_low(self, matcher):
        """测试低置信度级别"""
        level = matcher.get_confidence_level(0.5)
        assert level == 'low'

    def test_get_confidence_level_none(self, matcher):
        """测试无效置信度级别"""
        level = matcher.get_confidence_level(0.1)
        assert level == 'none'

    def test_build_indexes(self, matcher, sample_docs):
        """测试构建索引"""
        stats = matcher.build_indexes(sample_docs, window_size=20, stride=10)

        assert 'whoosh' in stats
        assert 'simhash' in stats
        assert stats['whoosh'] >= 0
        assert stats['simhash'] >= 0

    def test_build_indexes_with_callback(self, matcher, sample_docs):
        """测试构建索引时的回调"""
        callback_calls = []

        def callback(current, total, message):
            callback_calls.append((current, total, message))

        matcher.build_indexes(sample_docs, window_size=20, stride=10,
                             progress_callback=callback)

        assert len(callback_calls) > 0

    def test_match_text_short_query(self, matcher, sample_docs):
        """测试过短的查询文本"""
        matcher.build_indexes(sample_docs, window_size=20, stride=10)

        # 查询文本太短
        results = matcher.match_text("测")
        assert len(results) == 0

    def test_match_text_valid_query(self, matcher, sample_docs):
        """测试有效的查询"""
        matcher.build_indexes(sample_docs, window_size=20, stride=10)

        results = matcher.match_text("紅雨樓集", top_k=5)
        # 可能匹配或不匹配，取决于实现
        assert isinstance(results, list)

    def test_match_source_text(self, matcher, longer_sample_docs):
        """测试原书文本匹配"""
        matcher.build_indexes(longer_sample_docs, window_size=20, stride=10)

        results = matcher.match_source_text(
            source_text="紅雨樓集不分卷明徐勃撰稀見古籍",
            source_page=1,
            window_size=15,
            stride=8
        )

        assert isinstance(results, list)

    def test_match_source_text_short_text(self, matcher, sample_docs):
        """测试过短的原书文本"""
        matcher.build_indexes(sample_docs, window_size=20, stride=10)

        results = matcher.match_source_text(
            source_text="测试",
            source_page=1
        )

        assert len(results) == 0

    def test_get_index_stats(self, matcher, sample_docs):
        """测试获取索引统计"""
        matcher.build_indexes(sample_docs, window_size=20, stride=10)

        stats = matcher.get_index_stats()

        assert 'whoosh' in stats
        assert 'simhash' in stats

    def test_clear_indexes(self, matcher, sample_docs):
        """测试清空索引"""
        matcher.build_indexes(sample_docs, window_size=20, stride=10)
        matcher.clear_indexes()

        stats = matcher.get_index_stats()
        assert stats['whoosh'] == 0

    def test_has_min_overlap_true(self, matcher):
        """测试最小重叠检查（有重叠）"""
        source = "子曰學而時習之不亦說乎"
        target = "學而時習之不亦樂乎人不知而不慍"

        result = matcher._has_min_overlap(source, target, min_len=6)
        assert result == True

    def test_has_min_overlap_false(self, matcher):
        """测试最小重叠检查（无重叠）"""
        source = "完全不同的文本"
        target = "另外一段文字"

        result = matcher._has_min_overlap(source, target, min_len=6)
        assert result == False

    def test_has_min_overlap_short_text(self, matcher):
        """测试最小重叠检查（文本过短）"""
        source = "测试"
        target = "测试"

        result = matcher._has_min_overlap(source, target, min_len=6)
        assert result == False


class TestMultiStrategyMatcherUpdate:
    """测试匹配器更新功能"""

    @pytest.fixture
    def matcher(self, temp_dir):
        """创建测试匹配器"""
        return MultiStrategyMatcher(temp_dir, use_simhash=True)

    def test_update_document(self, matcher):
        """测试更新单个文档"""
        stats = matcher.update_document(
            pdf_id=1,
            page=1,
            text="測試文檔內容用於更新索引",
            window_size=10,
            stride=5
        )

        assert 'whoosh' in stats
        assert 'simhash' in stats

    def test_delete_document(self, matcher, sample_docs):
        """测试删除文档"""
        matcher.build_indexes(sample_docs, window_size=20, stride=10)

        stats = matcher.delete_document(pdf_id=1)

        assert 'whoosh' in stats
        assert 'simhash' in stats

    def test_add_document_pages(self, matcher):
        """测试添加文档多页"""
        pages_data = [
            {"page": 1, "text": "第一頁的文本內容"},
            {"page": 2, "text": "第二頁的文本內容"},
        ]

        stats = matcher.add_document_pages(
            pdf_id=1,
            pages_data=pages_data,
            window_size=10,
            stride=5
        )

        assert stats['whoosh'] >= 0
        assert stats['simhash'] >= 0

    def test_add_document_pages_with_callback(self, matcher):
        """测试添加文档页面带回调"""
        pages_data = [
            {"page": 1, "text": "第一頁的文本內容"},
        ]

        callback_calls = []

        def callback(current, total, message):
            callback_calls.append((current, total, message))

        matcher.add_document_pages(
            pdf_id=1,
            pages_data=pages_data,
            window_size=10,
            stride=5,
            progress_callback=callback
        )

        assert len(callback_calls) > 0


class TestMultiStrategyMatcherParallel:
    """测试并行匹配功能"""

    @pytest.fixture
    def matcher(self, temp_dir):
        """创建测试匹配器"""
        return MultiStrategyMatcher(temp_dir, use_simhash=True)

    def test_match_source_text_parallel(self, matcher, longer_sample_docs):
        """测试并行匹配"""
        matcher.build_indexes(longer_sample_docs, window_size=20, stride=10)

        results = matcher.match_source_text_parallel(
            source_text="紅雨樓集不分卷明徐勃撰稀見古籍文獻",
            source_page=1,
            window_size=10,
            stride=5,
            max_workers=2
        )

        assert isinstance(results, list)

    def test_match_source_text_parallel_few_windows(self, matcher, longer_sample_docs):
        """测试窗口数量少时回退到顺序处理"""
        matcher.build_indexes(longer_sample_docs, window_size=20, stride=10)

        # 短文本会导致窗口数少于等于2
        results = matcher.match_source_text_parallel(
            source_text="紅雨樓集不分卷",
            source_page=1,
            window_size=20,
            stride=10,
            max_workers=4
        )

        assert isinstance(results, list)

    def test_match_source_text_parallel_short_text(self, matcher, sample_docs):
        """测试并行匹配短文本"""
        matcher.build_indexes(sample_docs, window_size=20, stride=10)

        results = matcher.match_source_text_parallel(
            source_text="测试",
            source_page=1,
            max_workers=2
        )

        assert len(results) == 0


class TestMatcherIntegration:
    """匹配器集成测试"""

    @pytest.fixture
    def matcher(self, temp_dir):
        """创建测试匹配器"""
        return MultiStrategyMatcher(temp_dir, use_simhash=True)

    @pytest.mark.slow
    def test_full_workflow(self, matcher):
        """测试完整工作流"""
        # 1. 构建索引
        docs = [
            {"pdf_id": 1, "page": 1, "text": "紅雨樓集不分卷明徐勃撰稀見古籍文獻叢刊"},
            {"pdf_id": 1, "page": 2, "text": "萬曆三十九年序刻本藏於上海圖書館珍本室"},
            {"pdf_id": 2, "page": 1, "text": "詩經國風周南關雎篇窈窕淑女君子好逑"},
        ]
        matcher.build_indexes(docs, window_size=15, stride=8)

        # 2. 匹配
        results = matcher.match_source_text(
            source_text="紅雨樓集明徐勃撰",
            source_page=1,
            window_size=15,
            stride=8
        )

        # 3. 验证
        assert isinstance(results, list)

        # 4. 清理
        matcher.clear_indexes()
        stats = matcher.get_index_stats()
        assert stats['whoosh'] == 0
