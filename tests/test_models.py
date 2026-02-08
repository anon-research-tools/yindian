"""
数据模型测试
Tests for the data models
"""
import os
import sys
import pytest
import tempfile
import shutil
import sqlite3
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestProjectStatus:
    """测试项目状态枚举"""

    def test_status_values(self):
        """测试状态值"""
        from models.project import ProjectStatus

        assert ProjectStatus.NEW.value == "new"
        assert ProjectStatus.EXTRACTING.value == "extracting"
        assert ProjectStatus.OCR_RUNNING.value == "ocr_running"
        assert ProjectStatus.INDEXING.value == "indexing"
        assert ProjectStatus.MATCHING.value == "matching"
        assert ProjectStatus.COMPLETED.value == "completed"
        assert ProjectStatus.ERROR.value == "error"


class TestProject:
    """测试Project数据类"""

    def test_project_creation(self, temp_dir):
        """测试创建项目"""
        from models.project import Project, ProjectStatus

        project = Project(
            name="测试项目",
            project_dir=temp_dir
        )
        assert project.name == "测试项目"
        assert project.project_dir == temp_dir
        assert project.status == ProjectStatus.NEW

    def test_project_default_values(self, temp_dir):
        """测试默认值"""
        from models.project import Project

        project = Project(
            name="测试",
            project_dir=temp_dir
        )
        assert project.window_size == 60
        assert project.stride == 30
        assert project.min_overlap == 6
        assert project.whoosh_weight == 0.6
        assert project.simhash_weight == 0.4

    def test_project_threshold_defaults(self, temp_dir):
        """测试阈值默认值"""
        from models.project import Project

        project = Project(
            name="测试",
            project_dir=temp_dir
        )
        assert project.high_threshold == 0.9
        assert project.medium_threshold == 0.6
        assert project.low_threshold == 0.35

    def test_project_progress(self, temp_dir):
        """测试进度计算"""
        from models.project import Project

        project = Project(
            name="测试",
            project_dir=temp_dir,
            total_pages=100,
            processed_pages=50
        )
        assert project.progress == 50.0

    def test_project_progress_zero_total(self, temp_dir):
        """测试总页数为0时的进度"""
        from models.project import Project

        project = Project(
            name="测试",
            project_dir=temp_dir,
            total_pages=0
        )
        assert project.progress == 0.0

    def test_project_paths(self, temp_dir):
        """测试路径属性"""
        from models.project import Project

        project = Project(
            name="测试",
            project_dir=temp_dir
        )
        assert project.db_path == os.path.join(temp_dir, "project.db")
        assert project.images_dir == os.path.join(temp_dir, "images")
        assert project.ocr_dir == os.path.join(temp_dir, "ocr")
        assert project.index_dir == os.path.join(temp_dir, "index")
        assert project.output_dir == os.path.join(temp_dir, "output")

    def test_project_ensure_dirs(self, temp_dir):
        """测试创建目录"""
        from models.project import Project

        project = Project(
            name="测试",
            project_dir=temp_dir
        )
        project.ensure_dirs()

        assert os.path.exists(project.images_dir)
        assert os.path.exists(project.ocr_dir)
        assert os.path.exists(project.index_dir)
        assert os.path.exists(project.output_dir)

    def test_project_to_dict(self, temp_dir):
        """测试转换为字典"""
        from models.project import Project, ProjectStatus

        project = Project(
            name="测试",
            project_dir=temp_dir,
            status=ProjectStatus.COMPLETED
        )
        d = project.to_dict()

        assert d["name"] == "测试"
        assert d["status"] == "completed"

    def test_project_from_dict(self, temp_dir):
        """测试从字典创建"""
        from models.project import Project, ProjectStatus

        d = {
            "id": 1,
            "name": "测试",
            "project_dir": temp_dir,
            "status": "new",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00",
            "total_pages": 100,
            "processed_pages": 50,
            "current_step": "",
            "window_size": 60,
            "stride": 30,
            "min_overlap": 6,
            "whoosh_weight": 0.6,
            "simhash_weight": 0.4,
            "high_threshold": 0.9,
            "medium_threshold": 0.6,
            "low_threshold": 0.35,
            "total_matches": 10,
            "high_confidence_count": 5,
            "medium_confidence_count": 3,
            "low_confidence_count": 2
        }
        project = Project.from_dict(d)

        assert project.name == "测试"
        assert project.status == ProjectStatus.NEW
        assert project.total_pages == 100


class TestProjectManager:
    """测试项目管理器"""

    @pytest.fixture
    def manager(self, temp_dir):
        """创建项目管理器"""
        from models.project import ProjectManager
        return ProjectManager(root_dir=temp_dir)

    def test_init(self, manager, temp_dir):
        """测试初始化"""
        assert manager.root_dir == temp_dir
        assert os.path.exists(temp_dir)

    def test_create_project(self, manager):
        """测试创建项目"""
        project = manager.create_project("测试项目")

        assert project.name == "测试项目"
        assert os.path.exists(project.project_dir)
        assert os.path.exists(project.db_path)

    def test_create_project_duplicate_name(self, manager):
        """测试创建重名项目"""
        project1 = manager.create_project("测试项目")
        project2 = manager.create_project("测试项目")

        # 应该自动重命名
        assert project1.name != project2.name

    def test_list_projects(self, manager):
        """测试列出项目"""
        manager.create_project("项目1")
        manager.create_project("项目2")

        projects = manager.list_projects()

        assert len(projects) == 2

    def test_list_projects_empty(self, manager):
        """测试列出空项目列表"""
        projects = manager.list_projects()
        assert len(projects) == 0

    def test_save_and_load_project(self, manager):
        """测试保存和加载项目"""
        project = manager.create_project("测试项目")
        project.total_pages = 100
        project.processed_pages = 50
        manager.save_project(project)

        loaded = manager.load_project(project.project_dir)

        assert loaded.name == "测试项目"
        assert loaded.total_pages == 100
        assert loaded.processed_pages == 50

    def test_load_nonexistent_project(self, manager, temp_dir):
        """测试加载不存在的项目"""
        result = manager.load_project(os.path.join(temp_dir, "nonexistent"))
        assert result is None

    def test_delete_project(self, manager):
        """测试删除项目"""
        project = manager.create_project("测试项目")
        project_dir = project.project_dir

        manager.delete_project(project)

        assert not os.path.exists(project_dir)

    def test_compute_file_hash(self, temp_dir):
        """测试计算文件哈希"""
        from models.project import ProjectManager

        file_path = os.path.join(temp_dir, "test.txt")
        with open(file_path, 'w') as f:
            f.write("test content")

        hash1 = ProjectManager.compute_file_hash(file_path)
        hash2 = ProjectManager.compute_file_hash(file_path)

        assert hash1 == hash2
        assert len(hash1) == 64  # SHA256


class TestConfidenceLevel:
    """测试置信度级别"""

    def test_from_score_high(self):
        """测试高置信度"""
        from models.match_result import ConfidenceLevel

        level = ConfidenceLevel.from_score(0.95)
        assert level == ConfidenceLevel.HIGH

    def test_from_score_medium(self):
        """测试中置信度"""
        from models.match_result import ConfidenceLevel

        level = ConfidenceLevel.from_score(0.75)
        assert level == ConfidenceLevel.MEDIUM

    def test_from_score_low(self):
        """测试低置信度"""
        from models.match_result import ConfidenceLevel

        level = ConfidenceLevel.from_score(0.5)
        assert level == ConfidenceLevel.LOW

    def test_from_score_custom_thresholds(self):
        """测试自定义阈值"""
        from models.match_result import ConfidenceLevel

        level = ConfidenceLevel.from_score(
            0.85,
            high_threshold=0.95,
            medium_threshold=0.7,
            low_threshold=0.4
        )
        assert level == ConfidenceLevel.MEDIUM


class TestMatchResult:
    """测试匹配结果模型"""

    def test_match_result_creation(self):
        """测试创建匹配结果"""
        from models.match_result import MatchResult

        result = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="测试文本",
            target_doc_id=2,
            target_page=5,
            target_text="测试文本内容",
            confidence=0.85
        )

        assert result.source_doc_id == 1
        assert result.confidence == 0.85

    def test_match_result_confidence_level(self):
        """测试置信度级别属性"""
        from models.match_result import MatchResult, ConfidenceLevel

        result = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="测试",
            target_doc_id=2,
            target_page=1,
            target_text="测试",
            confidence=0.95
        )

        assert result.confidence_level == ConfidenceLevel.HIGH

    def test_match_result_match_length(self):
        """测试匹配长度计算"""
        from models.match_result import MatchResult

        result = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="子曰學而時習之不亦說乎",
            target_doc_id=2,
            target_page=1,
            target_text="子曰學而時習之不亦樂乎",
            confidence=0.8
        )

        length = result.match_length
        assert length > 0

    def test_match_result_to_dict(self):
        """测试转换为字典"""
        from models.match_result import MatchResult

        result = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="测试",
            target_doc_id=2,
            target_page=1,
            target_text="测试",
            confidence=0.9
        )

        d = result.to_dict()
        assert "source_doc_id" in d
        assert "confidence" in d


class TestMatchResultManager:
    """测试匹配结果管理器"""

    @pytest.fixture
    def manager(self, initialized_project_db):
        """创建管理器"""
        from models.match_result import MatchResultManager
        return MatchResultManager(initialized_project_db)

    def test_add_match(self, manager):
        """测试添加匹配结果"""
        from models.match_result import MatchResult

        match = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="测试文本",
            target_doc_id=2,
            target_page=5,
            target_text="测试文本内容",
            confidence=0.85
        )

        result = manager.add_match(match)
        assert result.id > 0

    def test_add_matches_batch(self, manager):
        """测试批量添加匹配结果"""
        from models.match_result import MatchResult

        matches = [
            MatchResult(
                source_doc_id=1,
                source_page=i,
                source_text=f"测试{i}",
                target_doc_id=2,
                target_page=i,
                target_text=f"测试{i}内容",
                confidence=0.8 + i * 0.01
            )
            for i in range(5)
        ]

        manager.add_matches_batch(matches)

        all_matches = manager.get_all_matches()
        assert len(all_matches) == 5

    def test_get_matches_by_source_page(self, manager):
        """测试按源页码获取匹配"""
        from models.match_result import MatchResult

        match = MatchResult(
            source_doc_id=1,
            source_page=5,
            source_text="测试",
            target_doc_id=2,
            target_page=1,
            target_text="测试内容",
            confidence=0.9
        )
        manager.add_match(match)

        results = manager.get_matches_by_source_page(1, 5)
        assert len(results) == 1
        assert results[0].source_page == 5

    def test_get_all_matches(self, manager):
        """测试获取所有匹配"""
        from models.match_result import MatchResult

        for i in range(3):
            match = MatchResult(
                source_doc_id=1,
                source_page=i,
                source_text="测试",
                target_doc_id=2,
                target_page=i,
                target_text="测试",
                confidence=0.8
            )
            manager.add_match(match)

        results = manager.get_all_matches()
        assert len(results) == 3

    def test_get_all_matches_min_confidence(self, manager):
        """测试按最小置信度过滤"""
        from models.match_result import MatchResult

        for conf in [0.5, 0.7, 0.9]:
            match = MatchResult(
                source_doc_id=1,
                source_page=1,
                source_text="测试",
                target_doc_id=2,
                target_page=1,
                target_text="测试",
                confidence=conf
            )
            manager.add_match(match)

        results = manager.get_all_matches(min_confidence=0.6)
        assert len(results) == 2

    def test_get_matches_by_confidence(self, manager):
        """测试按置信度排序获取"""
        from models.match_result import MatchResult

        for conf in [0.5, 0.9, 0.7]:
            match = MatchResult(
                source_doc_id=1,
                source_page=1,
                source_text="测试",
                target_doc_id=2,
                target_page=1,
                target_text="测试",
                confidence=conf
            )
            manager.add_match(match)

        results = manager.get_matches_by_confidence(limit=2)
        assert len(results) == 2
        assert results[0].confidence >= results[1].confidence

    def test_get_match_statistics(self, manager):
        """测试获取统计信息"""
        from models.match_result import MatchResult

        # 添加不同置信度的匹配
        for conf in [0.95, 0.75, 0.5, 0.4]:
            match = MatchResult(
                source_doc_id=1,
                source_page=1,
                source_text="测试",
                target_doc_id=2,
                target_page=1,
                target_text="测试",
                confidence=conf
            )
            manager.add_match(match)

        stats = manager.get_match_statistics()

        assert stats["total"] == 4
        assert stats["high_confidence"] == 1  # 0.95
        assert stats["medium_confidence"] == 1  # 0.75
        assert stats["low_confidence"] == 2  # 0.5, 0.4

    def test_clear_matches(self, manager):
        """测试清除匹配"""
        from models.match_result import MatchResult

        match = MatchResult(
            source_doc_id=1,
            source_page=1,
            source_text="测试",
            target_doc_id=2,
            target_page=1,
            target_text="测试",
            confidence=0.9
        )
        manager.add_match(match)

        manager.clear_matches()

        results = manager.get_all_matches()
        assert len(results) == 0

    def test_get_unique_source_pages(self, manager):
        """测试获取有匹配的页码"""
        from models.match_result import MatchResult

        for page in [1, 3, 5]:
            match = MatchResult(
                source_doc_id=1,
                source_page=page,
                source_text="测试",
                target_doc_id=2,
                target_page=1,
                target_text="测试",
                confidence=0.9
            )
            manager.add_match(match)

        pages = manager.get_unique_source_pages()
        assert pages == [1, 3, 5]
