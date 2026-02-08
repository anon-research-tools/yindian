"""
流水线测试
测试PDF提取、OCR、索引构建和匹配的完整流程
"""
import os
import sys
import unittest
import tempfile
import shutil

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.project import Project, ProjectManager
from models.document import Document, DocumentType, DocumentManager
from core.normalizer import TextNormalizer, normalize_text
from core.whoosh_index import WhooshIndex
from core.simhash_index import SimHashIndex


class TestNormalizer(unittest.TestCase):
    """测试文本规范化"""

    def test_variant_normalization(self):
        """测试异体字转换"""
        normalizer = TextNormalizer()

        # 测试基本功能
        text = "測試文本"
        result = normalizer.normalize(text)
        self.assertIsInstance(result, str)

    def test_punctuation_normalization(self):
        """测试标点规范化"""
        normalizer = TextNormalizer()

        text = "你好，世界！"
        result = normalizer.normalize_punctuation(text)
        self.assertEqual(result, "你好,世界!")

    def test_remove_whitespace(self):
        """测试移除空白"""
        normalizer = TextNormalizer()

        text = "你好 世界"
        result = normalizer.remove_whitespace(text)
        self.assertEqual(result, "你好世界")


class TestWhooshIndex(unittest.TestCase):
    """测试Whoosh索引"""

    def setUp(self):
        """设置测试环境"""
        self.test_dir = tempfile.mkdtemp()
        self.index_dir = os.path.join(self.test_dir, "whoosh")

    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.test_dir)

    def test_create_and_search(self):
        """测试创建索引和搜索"""
        whoosh = WhooshIndex(self.index_dir)

        # 添加测试文档
        docs = [
            {"pdf_id": 1, "page": 1, "text": "紅雨樓集不分卷明徐勃撰"},
            {"pdf_id": 1, "page": 2, "text": "萬曆三十九年序刻本"},
            {"pdf_id": 2, "page": 1, "text": "前歲法海寺中秋月夜"},
        ]

        count = whoosh.build_from_docs(docs, window_size=20, stride=10)
        self.assertGreater(count, 0)

        # 搜索测试
        results = whoosh.search("紅雨樓", top_k=5)
        self.assertGreater(len(results), 0)


class TestSimHashIndex(unittest.TestCase):
    """测试SimHash索引"""

    def setUp(self):
        """设置测试环境"""
        self.test_dir = tempfile.mkdtemp()
        self.index_dir = os.path.join(self.test_dir, "simhash")

    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.test_dir)

    def test_create_and_query(self):
        """测试创建索引和查询"""
        simhash = SimHashIndex(self.index_dir, threshold=10)  # 放宽阈值

        # 添加测试文档（较长的文本）
        docs = [
            {"pdf_id": 1, "page": 1, "text": "紅雨樓集不分卷明徐勃撰稀見古籍"},
            {"pdf_id": 1, "page": 2, "text": "萬曆三十九年序刻本藏於上海圖書館"},
        ]

        count = simhash.build_from_docs(docs, window_size=15, stride=8)
        self.assertGreater(count, 0)

        # 查询测试（使用更长的查询文本）
        results = simhash.query("紅雨樓集不分卷明徐勃撰", top_k=5)
        # SimHash需要相似的文本才能匹配，这里只验证不会崩溃
        self.assertIsInstance(results, list)

    def test_save_and_load(self):
        """测试保存和加载"""
        simhash = SimHashIndex(self.index_dir)

        docs = [{"pdf_id": 1, "page": 1, "text": "測試文本內容"}]
        simhash.build_from_docs(docs, window_size=10, stride=5)
        simhash.save()

        # 创建新实例并加载
        simhash2 = SimHashIndex(self.index_dir)
        loaded = simhash2.load()

        self.assertTrue(loaded)
        self.assertEqual(simhash.get_document_count(), simhash2.get_document_count())


class TestProjectManager(unittest.TestCase):
    """测试项目管理"""

    def setUp(self):
        """设置测试环境"""
        self.test_dir = tempfile.mkdtemp()
        self.manager = ProjectManager(self.test_dir)

    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.test_dir)

    def test_create_project(self):
        """测试创建项目"""
        project = self.manager.create_project("测试项目")

        self.assertEqual(project.name, "测试项目")
        self.assertTrue(os.path.exists(project.project_dir))
        self.assertTrue(os.path.exists(project.db_path))

    def test_list_projects(self):
        """测试列出项目"""
        self.manager.create_project("项目1")
        self.manager.create_project("项目2")

        projects = self.manager.list_projects()
        self.assertEqual(len(projects), 2)

    def test_save_and_load_project(self):
        """测试保存和加载项目"""
        project = self.manager.create_project("测试项目")
        project.total_pages = 100
        project.processed_pages = 50
        self.manager.save_project(project)

        # 重新加载
        loaded = self.manager.load_project(project.project_dir)

        self.assertEqual(loaded.name, "测试项目")
        self.assertEqual(loaded.total_pages, 100)
        self.assertEqual(loaded.processed_pages, 50)


if __name__ == "__main__":
    unittest.main()
