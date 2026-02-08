"""
缓存管理器
处理项目缓存的清理和归档
"""
import os
import shutil
import sqlite3
from datetime import datetime
from typing import Optional, Tuple
from pathlib import Path

from core.logging_config import get_logger
from models.project import Project

logger = get_logger("cache_manager")


class CacheManager:
    """项目缓存管理器"""

    def __init__(self, project: Project):
        """
        初始化缓存管理器

        Args:
            project: 项目对象
        """
        self.project = project

    def get_cache_size(self) -> Tuple[float, dict]:
        """
        获取缓存大小

        Returns:
            (总大小MB, 各目录大小字典)
        """
        sizes = {}
        total = 0

        cache_dirs = {
            'images': self.project.images_dir,
            'ocr': self.project.ocr_dir,
            'index': self.project.index_dir,
        }

        for name, path in cache_dirs.items():
            size = self._get_dir_size(path)
            sizes[name] = size
            total += size

        # 数据库大小
        if os.path.exists(self.project.db_path):
            db_size = os.path.getsize(self.project.db_path) / (1024 * 1024)
            sizes['database'] = db_size
            total += db_size

        return total, sizes

    def _get_dir_size(self, path: str) -> float:
        """获取目录大小（MB）"""
        if not os.path.exists(path):
            return 0.0

        total = 0
        for dirpath, _, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    total += os.path.getsize(fp)
                except OSError:
                    pass
        return total / (1024 * 1024)

    def cleanup_images(self) -> float:
        """
        清理图片缓存

        Returns:
            清理的大小（MB）
        """
        size = self._get_dir_size(self.project.images_dir)
        if os.path.exists(self.project.images_dir):
            shutil.rmtree(self.project.images_dir)
            os.makedirs(self.project.images_dir, exist_ok=True)
            logger.info(f"清理图片缓存: {size:.1f} MB")
        return size

    def cleanup_ocr(self) -> float:
        """
        清理OCR缓存（文件和数据库）

        Returns:
            清理的大小（MB）
        """
        size = self._get_dir_size(self.project.ocr_dir)

        # 清理文件
        if os.path.exists(self.project.ocr_dir):
            shutil.rmtree(self.project.ocr_dir)
            os.makedirs(self.project.ocr_dir, exist_ok=True)

        # 清理数据库OCR缓存表
        try:
            with sqlite3.connect(self.project.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ocr_cache")
                conn.commit()
        except Exception as e:
            logger.warning(f"清理OCR数据库缓存失败: {e}")

        logger.info(f"清理OCR缓存: {size:.1f} MB")
        return size

    def cleanup_index(self) -> float:
        """
        清理索引缓存

        Returns:
            清理的大小（MB）
        """
        size = self._get_dir_size(self.project.index_dir)
        if os.path.exists(self.project.index_dir):
            shutil.rmtree(self.project.index_dir)
            os.makedirs(self.project.index_dir, exist_ok=True)
            logger.info(f"清理索引缓存: {size:.1f} MB")
        return size

    def cleanup_all(self) -> float:
        """
        清理所有缓存（保留输出报告和数据库结构）

        Returns:
            清理的总大小（MB）
        """
        total = 0
        total += self.cleanup_images()
        total += self.cleanup_ocr()
        total += self.cleanup_index()

        logger.info(f"清理所有缓存完成，共释放: {total:.1f} MB")
        return total

    def archive_results(self, archive_dir: str) -> str:
        """
        归档处理结果到指定目录

        Args:
            archive_dir: 归档目标目录

        Returns:
            归档文件路径
        """
        # 创建归档目录
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"{self.project.name}_{timestamp}"
        archive_path = os.path.join(archive_dir, archive_name)
        os.makedirs(archive_path, exist_ok=True)

        # 复制输出报告
        if os.path.exists(self.project.output_dir):
            output_dest = os.path.join(archive_path, "reports")
            shutil.copytree(self.project.output_dir, output_dest)

        # 复制数据库（包含匹配结果）
        if os.path.exists(self.project.db_path):
            shutil.copy(self.project.db_path, archive_path)

        # 可选：复制OCR文本结果
        if os.path.exists(self.project.ocr_dir):
            ocr_dest = os.path.join(archive_path, "ocr_results")
            shutil.copytree(self.project.ocr_dir, ocr_dest)

        logger.info(f"归档完成: {archive_path}")
        return archive_path

    def reset_project(self) -> None:
        """
        重置项目（清理所有缓存和匹配结果，准备处理新一批文档）
        """
        # 清理缓存
        self.cleanup_all()

        # 清理匹配结果
        try:
            with sqlite3.connect(self.project.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM matches")
                cursor.execute("DELETE FROM documents")
                cursor.execute("DELETE FROM ocr_cache")
                conn.commit()
        except Exception as e:
            logger.warning(f"清理数据库失败: {e}")

        # 清理输出目录
        if os.path.exists(self.project.output_dir):
            shutil.rmtree(self.project.output_dir)
            os.makedirs(self.project.output_dir, exist_ok=True)

        # 重置项目状态
        from models.project import ProjectStatus, ProjectManager
        self.project.status = ProjectStatus.NEW
        self.project.total_pages = 0
        self.project.processed_pages = 0
        self.project.current_step = ""
        self.project.total_matches = 0
        self.project.high_confidence_count = 0
        self.project.medium_confidence_count = 0
        self.project.low_confidence_count = 0

        # 保存状态
        pm = ProjectManager()
        pm.save_project(self.project)

        logger.info("项目已重置，准备处理新一批文档")
