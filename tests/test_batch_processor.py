"""
批量处理器单元测试
"""
import os
import sys
import unittest
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.batch_processor import (
    BatchProcessor, BatchItem, BatchItemStatus, BatchProcessorBuilder
)
from models.project import Project, ProjectStatus


class TestBatchItemStatus(unittest.TestCase):
    """BatchItemStatus 枚举测试"""

    def test_status_values(self):
        """测试状态枚举值"""
        self.assertEqual(BatchItemStatus.PENDING.value, "pending")
        self.assertEqual(BatchItemStatus.PROCESSING.value, "processing")
        self.assertEqual(BatchItemStatus.COMPLETED.value, "completed")
        self.assertEqual(BatchItemStatus.FAILED.value, "failed")
        self.assertEqual(BatchItemStatus.CANCELLED.value, "cancelled")


class TestBatchItem(unittest.TestCase):
    """BatchItem 数据类测试"""

    def setUp(self):
        """设置测试环境"""
        self.project = Mock(spec=Project)
        self.project.name = "测试项目"
        self.project.project_dir = "/tmp/test_project"

    def test_batch_item_creation(self):
        """测试批处理项创建"""
        item = BatchItem(
            id=1,
            project=self.project,
            source_file="/path/to/source.pdf",
            target_files=["/path/to/target1.pdf", "/path/to/target2.pdf"]
        )

        self.assertEqual(item.id, 1)
        self.assertEqual(item.project.name, "测试项目")
        self.assertEqual(item.source_file, "/path/to/source.pdf")
        self.assertEqual(len(item.target_files), 2)
        self.assertEqual(item.status, BatchItemStatus.PENDING)
        self.assertEqual(item.progress, 0.0)

    def test_display_name(self):
        """测试显示名称"""
        item = BatchItem(
            id=1,
            project=self.project,
            source_file="/path/to/source.pdf",
            target_files=[]
        )
        self.assertEqual(item.display_name, "测试项目")

    def test_status_text(self):
        """测试状态文本"""
        item = BatchItem(
            id=1,
            project=self.project,
            source_file="/path/to/source.pdf",
            target_files=[]
        )

        item.status = BatchItemStatus.PENDING
        self.assertEqual(item.status_text, "等待中")

        item.status = BatchItemStatus.PROCESSING
        self.assertEqual(item.status_text, "处理中")

        item.status = BatchItemStatus.COMPLETED
        self.assertEqual(item.status_text, "已完成")

        item.status = BatchItemStatus.FAILED
        self.assertEqual(item.status_text, "失败")

        item.status = BatchItemStatus.CANCELLED
        self.assertEqual(item.status_text, "已取消")

    def test_duration_text_not_started(self):
        """测试未开始时的时长文本"""
        item = BatchItem(
            id=1,
            project=self.project,
            source_file="/path/to/source.pdf",
            target_files=[]
        )
        self.assertEqual(item.duration_text, "")

    def test_duration_text_in_progress(self):
        """测试进行中的时长文本"""
        from datetime import datetime, timedelta

        item = BatchItem(
            id=1,
            project=self.project,
            source_file="/path/to/source.pdf",
            target_files=[]
        )

        # 设置30秒前开始
        start_time = datetime.now() - timedelta(seconds=30)
        item.started_at = start_time.isoformat()

        duration_text = item.duration_text
        # 应该显示大约30秒
        self.assertIn("秒", duration_text)


class TestBatchProcessor(unittest.TestCase):
    """BatchProcessor 测试"""

    def setUp(self):
        """设置测试环境"""
        self.processor = BatchProcessor(
            ocr_engine="paddle",
            gemini_api_key="",
            ocr_workers=2
        )

        self.mock_project = Mock(spec=Project)
        self.mock_project.name = "测试项目"
        self.mock_project.project_dir = "/tmp/test_project"

    def test_processor_initialization(self):
        """测试处理器初始化"""
        self.assertEqual(self.processor.ocr_engine, "paddle")
        self.assertEqual(self.processor.ocr_workers, 2)
        self.assertFalse(self.processor.is_running())
        self.assertEqual(len(self.processor.get_items()), 0)

    def test_add_item(self):
        """测试添加处理项"""
        item = self.processor.add_item(
            project=self.mock_project,
            source_file="/path/to/source.pdf",
            target_files=["/path/to/target.pdf"]
        )

        self.assertEqual(item.id, 1)
        self.assertEqual(len(self.processor.get_items()), 1)

    def test_add_multiple_items(self):
        """测试添加多个处理项"""
        for i in range(3):
            project = Mock(spec=Project)
            project.name = f"项目{i+1}"
            self.processor.add_item(
                project=project,
                source_file=f"/path/to/source{i}.pdf",
                target_files=[f"/path/to/target{i}.pdf"]
            )

        self.assertEqual(len(self.processor.get_items()), 3)

    def test_remove_item(self):
        """测试移除处理项"""
        item = self.processor.add_item(
            project=self.mock_project,
            source_file="/path/to/source.pdf",
            target_files=["/path/to/target.pdf"]
        )

        result = self.processor.remove_item(item.id)
        self.assertTrue(result)
        self.assertEqual(len(self.processor.get_items()), 0)

    def test_remove_nonexistent_item(self):
        """测试移除不存在的项"""
        result = self.processor.remove_item(999)
        self.assertFalse(result)

    def test_move_item_up(self):
        """测试上移项目"""
        for i in range(3):
            project = Mock(spec=Project)
            project.name = f"项目{i+1}"
            self.processor.add_item(
                project=project,
                source_file=f"/path/to/source{i}.pdf",
                target_files=[]
            )

        items = self.processor.get_items()
        second_item_id = items[1].id

        result = self.processor.move_item_up(second_item_id)
        self.assertTrue(result)

        # 验证顺序变化
        new_items = self.processor.get_items()
        self.assertEqual(new_items[0].id, second_item_id)

    def test_move_item_down(self):
        """测试下移项目"""
        for i in range(3):
            project = Mock(spec=Project)
            project.name = f"项目{i+1}"
            self.processor.add_item(
                project=project,
                source_file=f"/path/to/source{i}.pdf",
                target_files=[]
            )

        items = self.processor.get_items()
        first_item_id = items[0].id

        result = self.processor.move_item_down(first_item_id)
        self.assertTrue(result)

        # 验证顺序变化
        new_items = self.processor.get_items()
        self.assertEqual(new_items[1].id, first_item_id)

    def test_clear(self):
        """测试清空队列"""
        for i in range(3):
            project = Mock(spec=Project)
            project.name = f"项目{i+1}"
            self.processor.add_item(
                project=project,
                source_file=f"/path/to/source{i}.pdf",
                target_files=[]
            )

        self.processor.clear()
        self.assertEqual(len(self.processor.get_items()), 0)

    def test_get_statistics(self):
        """测试获取统计信息"""
        for i in range(5):
            project = Mock(spec=Project)
            project.name = f"项目{i+1}"
            item = self.processor.add_item(
                project=project,
                source_file=f"/path/to/source{i}.pdf",
                target_files=[]
            )
            # 设置不同状态
            if i < 2:
                item.status = BatchItemStatus.COMPLETED
                item.total_matches = 10
            elif i < 3:
                item.status = BatchItemStatus.FAILED
            # 其余保持 PENDING

        stats = self.processor.get_statistics()
        self.assertEqual(stats["total"], 5)
        self.assertEqual(stats["completed"], 2)
        self.assertEqual(stats["failed"], 1)
        self.assertEqual(stats["pending"], 2)
        self.assertEqual(stats["total_matches"], 20)

    def test_callbacks_registration(self):
        """测试回调注册"""
        progress_cb = Mock()
        item_complete_cb = Mock()
        batch_complete_cb = Mock()
        item_progress_cb = Mock()

        self.processor.set_progress_callback(progress_cb)
        self.processor.set_item_complete_callback(item_complete_cb)
        self.processor.set_batch_complete_callback(batch_complete_cb)
        self.processor.set_item_progress_callback(item_progress_cb)

        self.assertEqual(self.processor._progress_callback, progress_cb)
        self.assertEqual(self.processor._item_complete_callback, item_complete_cb)
        self.assertEqual(self.processor._batch_complete_callback, batch_complete_cb)
        self.assertEqual(self.processor._item_progress_callback, item_progress_cb)


class TestBatchProcessorBuilder(unittest.TestCase):
    """BatchProcessorBuilder 测试"""

    def test_builder_chain(self):
        """测试构建器链式调用"""
        builder = BatchProcessorBuilder()

        result = builder.set_ocr_engine("gemini", "test_api_key")
        self.assertEqual(result, builder)

        result = builder.set_ocr_workers(4)
        self.assertEqual(result, builder)

    def test_builder_settings(self):
        """测试构建器设置"""
        builder = BatchProcessorBuilder()
        builder.set_ocr_engine("gemini", "test_api_key")
        builder.set_ocr_workers(4)

        self.assertEqual(builder._ocr_engine, "gemini")
        self.assertEqual(builder._gemini_api_key, "test_api_key")
        self.assertEqual(builder._ocr_workers, 4)


if __name__ == "__main__":
    unittest.main()
