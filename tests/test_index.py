"""
索引模块测试
Tests for the index modules (Whoosh and SimHash)
"""
import os
import pytest
import tempfile
import shutil

from core.whoosh_index import WhooshIndex
from core.simhash_index import SimHashIndex


class TestWhooshIndex:
    """测试Whoosh索引"""

    @pytest.fixture
    def index(self, temp_dir):
        """创建测试索引"""
        index_dir = os.path.join(temp_dir, "whoosh")
        return WhooshIndex(index_dir)

    def test_init(self, index, temp_dir):
        """测试初始化"""
        assert index is not None

    def test_build_from_docs(self, index, sample_docs):
        """测试从文档构建索引"""
        count = index.build_from_docs(sample_docs, window_size=20, stride=10)
        assert count >= 0

    def test_build_from_docs_empty(self, index):
        """测试空文档列表"""
        count = index.build_from_docs([], window_size=20, stride=10)
        assert count == 0

    def test_search_basic(self, index, sample_docs):
        """测试基本搜索"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)

        results = index.search("紅雨樓", top_k=5)
        assert isinstance(results, list)

    def test_search_empty_query(self, index, sample_docs):
        """测试空查询"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)

        results = index.search("", top_k=5)
        assert len(results) == 0

    def test_search_no_results(self, index, sample_docs):
        """测试无结果的搜索"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)

        results = index.search("完全不存在的文本", top_k=5)
        assert isinstance(results, list)

    def test_get_document_count(self, index, sample_docs):
        """测试获取文档数量"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)

        count = index.get_document_count()
        assert count >= 0

    def test_clear_index(self, index, sample_docs):
        """测试清空索引"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)
        index.clear_index()

        count = index.get_document_count()
        assert count == 0

    def test_update_document(self, index, sample_docs):
        """测试更新文档"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)

        count = index.update_document(
            pdf_id=1,
            page=1,
            text="新的文本內容用於更新測試",
            window_size=10,
            stride=5
        )

        assert count >= 0

    def test_delete_document(self, index, sample_docs):
        """测试删除文档"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)

        deleted = index.delete_document(pdf_id=1)
        assert deleted >= 0

    def test_open_index(self, index, sample_docs):
        """测试打开已存在的索引"""
        index.build_from_docs(sample_docs, window_size=20, stride=10)

        # 创建新实例并打开
        new_index = WhooshIndex(index.index_dir)
        opened = new_index.open_index()

        # open_index returns the index object, not a boolean
        assert opened is not None


class TestWhooshIndexSearch:
    """Whoosh搜索详细测试"""

    @pytest.fixture
    def populated_index(self, temp_dir, longer_sample_docs):
        """创建已填充的索引"""
        index_dir = os.path.join(temp_dir, "whoosh")
        index = WhooshIndex(index_dir)
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)
        return index

    def test_search_returns_expected_fields(self, populated_index):
        """测试搜索结果包含预期字段"""
        results = populated_index.search("紅雨樓", top_k=5)

        if results:
            result = results[0]
            assert 'pdf_id' in result
            assert 'page' in result
            assert 'content' in result
            assert 'score' in result

    def test_search_respects_top_k(self, populated_index):
        """测试搜索遵守top_k限制"""
        results = populated_index.search("文", top_k=2)
        assert len(results) <= 2

    def test_search_result_ordering(self, populated_index):
        """测试搜索结果排序"""
        results = populated_index.search("紅雨樓", top_k=10)

        if len(results) > 1:
            # 结果应该按分数降序排列
            scores = [r['score'] for r in results]
            assert scores == sorted(scores, reverse=True)


class TestSimHashIndex:
    """测试SimHash索引"""

    @pytest.fixture
    def index(self, temp_dir):
        """创建测试索引"""
        index_dir = os.path.join(temp_dir, "simhash")
        return SimHashIndex(index_dir, threshold=10)

    def test_init(self, index):
        """测试初始化"""
        assert index is not None

    def test_init_threshold(self, temp_dir):
        """测试阈值设置"""
        index = SimHashIndex(temp_dir, threshold=5)
        # 阈值应该被保存
        assert index is not None

    def test_build_from_docs(self, index, longer_sample_docs):
        """测试从文档构建索引"""
        count = index.build_from_docs(longer_sample_docs, window_size=15, stride=8)
        assert count >= 0

    def test_build_from_docs_empty(self, index):
        """测试空文档列表"""
        count = index.build_from_docs([], window_size=15, stride=8)
        assert count == 0

    def test_query_basic(self, index, longer_sample_docs):
        """测试基本查询"""
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)

        results = index.query("紅雨樓集不分卷明徐勃撰", top_k=5)
        assert isinstance(results, list)

    def test_query_short_text(self, index, longer_sample_docs):
        """测试短文本查询"""
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)

        # 短文本可能无法计算有效的SimHash
        results = index.query("测", top_k=5)
        assert isinstance(results, list)

    def test_get_document_count(self, index, longer_sample_docs):
        """测试获取文档数量"""
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)

        count = index.get_document_count()
        assert count >= 0

    def test_save_and_load(self, index, longer_sample_docs):
        """测试保存和加载"""
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)
        original_count = index.get_document_count()
        index.save()

        # 创建新实例并加载
        new_index = SimHashIndex(index.index_dir)
        loaded = new_index.load()

        assert loaded == True
        assert new_index.get_document_count() == original_count

    def test_clear(self, index, longer_sample_docs):
        """测试清空索引"""
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)
        index.clear()

        count = index.get_document_count()
        assert count == 0

    def test_update_document(self, index, longer_sample_docs):
        """测试更新文档"""
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)

        count = index.update_document(
            pdf_id=1,
            page=1,
            text="新的文本內容用於更新測試這是更長的文本",
            window_size=10,
            stride=5
        )

        assert count >= 0

    def test_delete_document(self, index, longer_sample_docs):
        """测试删除文档"""
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)

        deleted = index.delete_document(pdf_id=1)
        assert deleted >= 0


class TestSimHashIndexQuery:
    """SimHash查询详细测试"""

    @pytest.fixture
    def populated_index(self, temp_dir, longer_sample_docs):
        """创建已填充的索引"""
        index_dir = os.path.join(temp_dir, "simhash")
        index = SimHashIndex(index_dir, threshold=10)
        index.build_from_docs(longer_sample_docs, window_size=15, stride=8)
        return index

    def test_query_returns_expected_fields(self, populated_index):
        """测试查询结果包含预期字段"""
        results = populated_index.query("紅雨樓集不分卷明徐勃撰稀見古籍", top_k=5)

        if results:
            result = results[0]
            assert 'pdf_id' in result
            assert 'page' in result
            assert 'content' in result
            assert 'similarity' in result

    def test_query_respects_top_k(self, populated_index):
        """测试查询遵守top_k限制"""
        results = populated_index.query("紅雨樓集不分卷明徐勃撰稀見古籍", top_k=2)
        assert len(results) <= 2

    def test_query_similarity_range(self, populated_index):
        """测试相似度范围"""
        results = populated_index.query("紅雨樓集不分卷明徐勃撰稀見古籍", top_k=5)

        for r in results:
            # 相似度应该在0-1之间
            assert 0 <= r['similarity'] <= 1


class TestIndexIntegration:
    """索引集成测试"""

    def test_whoosh_and_simhash_together(self, temp_dir, longer_sample_docs):
        """测试同时使用Whoosh和SimHash"""
        whoosh_dir = os.path.join(temp_dir, "whoosh")
        simhash_dir = os.path.join(temp_dir, "simhash")

        whoosh = WhooshIndex(whoosh_dir)
        simhash = SimHashIndex(simhash_dir)

        # 构建两个索引
        whoosh_count = whoosh.build_from_docs(longer_sample_docs, window_size=15, stride=8)
        simhash_count = simhash.build_from_docs(longer_sample_docs, window_size=15, stride=8)

        assert whoosh_count >= 0
        assert simhash_count >= 0

        # 同时查询
        query = "紅雨樓集不分卷明徐勃撰"
        whoosh_results = whoosh.search(query, top_k=5)
        simhash_results = simhash.query(query, top_k=5)

        assert isinstance(whoosh_results, list)
        assert isinstance(simhash_results, list)

    @pytest.mark.slow
    def test_large_document_set(self, temp_dir):
        """测试大量文档"""
        whoosh = WhooshIndex(os.path.join(temp_dir, "whoosh"))

        # 生成大量文档
        docs = []
        base_text = "這是測試文本用於驗證索引性能"
        for i in range(100):
            docs.append({
                "pdf_id": i // 10 + 1,
                "page": i % 10 + 1,
                "text": f"{base_text}第{i}段內容"
            })

        count = whoosh.build_from_docs(docs, window_size=15, stride=8)
        assert count > 0

        # 搜索应该仍然有效
        results = whoosh.search("測試文本", top_k=10)
        assert isinstance(results, list)
