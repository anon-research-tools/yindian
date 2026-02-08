"""
项目数据模型
管理项目配置、状态和数据存储
"""
import os
import json
import sqlite3
import hashlib
from datetime import datetime
from typing import List, Dict
from enum import Enum
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field, asdict

from core.logging_config import get_logger

logger = get_logger("project")


class ProjectStatus(Enum):
    """项目状态"""
    NEW = "new"  # 新建
    EXTRACTING = "extracting"  # 提取PDF中
    OCR_RUNNING = "ocr_running"  # OCR识别中
    INDEXING = "indexing"  # 构建索引中
    MATCHING = "matching"  # 匹配中
    COMPLETED = "completed"  # 完成
    ERROR = "error"  # 出错


@dataclass
class Project:
    """项目模型"""
    id: int = 0
    name: str = ""
    created_at: str = ""
    updated_at: str = ""
    status: ProjectStatus = ProjectStatus.NEW
    project_dir: str = ""

    # 处理进度
    total_pages: int = 0
    processed_pages: int = 0
    current_step: str = ""

    # 配置参数
    window_size: int = 60
    stride: int = 30
    min_overlap: int = 6
    whoosh_weight: float = 0.6
    simhash_weight: float = 0.4

    # 匹配阈值设置
    high_threshold: float = 0.9
    medium_threshold: float = 0.6
    low_threshold: float = 0.35

    # 统计信息
    total_matches: int = 0
    high_confidence_count: int = 0
    medium_confidence_count: int = 0
    low_confidence_count: int = 0

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at

    @property
    def progress(self) -> float:
        """计算进度百分比"""
        if self.total_pages == 0:
            return 0.0
        return self.processed_pages / self.total_pages * 100

    @property
    def db_path(self) -> str:
        """数据库路径"""
        return os.path.join(self.project_dir, "project.db")

    @property
    def images_dir(self) -> str:
        """图片目录"""
        return os.path.join(self.project_dir, "images")

    @property
    def ocr_dir(self) -> str:
        """OCR结果目录"""
        return os.path.join(self.project_dir, "ocr")

    @property
    def index_dir(self) -> str:
        """索引目录"""
        return os.path.join(self.project_dir, "index")

    @property
    def output_dir(self) -> str:
        """输出目录"""
        return os.path.join(self.project_dir, "output")

    def ensure_dirs(self):
        """确保目录存在"""
        for d in [self.project_dir, self.images_dir, self.ocr_dir,
                  self.index_dir, self.output_dir]:
            os.makedirs(d, exist_ok=True)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        d = asdict(self)
        d["status"] = self.status.value
        return d

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Project":
        """从字典创建"""
        d = d.copy()
        d["status"] = ProjectStatus(d.get("status", "new"))
        return cls(**d)


class ProjectManager:
    """项目管理器"""

    # 默认项目存储根目录
    DEFAULT_ROOT = os.path.expanduser("~/引典项目")

    def __init__(self, root_dir: str = None):
        """
        初始化项目管理器

        Args:
            root_dir: 项目根目录，默认为 ~/引典项目
        """
        self.root_dir = root_dir or self.DEFAULT_ROOT
        os.makedirs(self.root_dir, exist_ok=True)

    def list_projects(self) -> List[Project]:
        """列出所有项目"""
        projects = []
        if not os.path.exists(self.root_dir):
            return projects

        for name in os.listdir(self.root_dir):
            project_dir = os.path.join(self.root_dir, name)
            if os.path.isdir(project_dir):
                db_path = os.path.join(project_dir, "project.db")
                if os.path.exists(db_path):
                    project = self.load_project(project_dir)
                    if project:
                        projects.append(project)

        # 按更新时间排序
        projects.sort(key=lambda p: p.updated_at, reverse=True)
        return projects

    def create_project(self, name: str) -> Project:
        """
        创建新项目

        Args:
            name: 项目名称

        Returns:
            新创建的项目
        """
        # 确保名称唯一
        project_dir = os.path.join(self.root_dir, name)
        if os.path.exists(project_dir):
            # 添加时间戳后缀
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"{name}_{timestamp}"
            project_dir = os.path.join(self.root_dir, name)

        # 创建项目
        project = Project(
            name=name,
            project_dir=project_dir,
        )
        project.ensure_dirs()

        # 初始化数据库
        self._init_database(project)

        # 保存项目
        self.save_project(project)

        return project

    def load_project(self, project_dir: str) -> Optional[Project]:
        """
        加载项目

        Args:
            project_dir: 项目目录

        Returns:
            项目对象，如果不存在返回None
        """
        db_path = os.path.join(project_dir, "project.db")
        if not os.path.exists(db_path):
            return None

        try:
            with sqlite3.connect(db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                cursor.execute("SELECT * FROM project WHERE id = 1")
                row = cursor.fetchone()

                if row:
                    # 获取阈值字段（兼容旧数据库）
                    row_dict = dict(row)
                    high_threshold = row_dict.get("high_threshold", 0.9)
                    medium_threshold = row_dict.get("medium_threshold", 0.6)
                    low_threshold = row_dict.get("low_threshold", 0.35)

                    return Project(
                        id=row["id"],
                        name=row["name"],
                        created_at=row["created_at"],
                        updated_at=row["updated_at"],
                        status=ProjectStatus(row["status"]),
                        project_dir=project_dir,
                        total_pages=row["total_pages"],
                        processed_pages=row["processed_pages"],
                        current_step=row["current_step"] or "",
                        window_size=row["window_size"],
                        stride=row["stride"],
                        min_overlap=row["min_overlap"],
                        whoosh_weight=row["whoosh_weight"],
                        simhash_weight=row["simhash_weight"],
                        high_threshold=high_threshold,
                        medium_threshold=medium_threshold,
                        low_threshold=low_threshold,
                        total_matches=row["total_matches"],
                        high_confidence_count=row["high_confidence_count"],
                        medium_confidence_count=row["medium_confidence_count"],
                        low_confidence_count=row["low_confidence_count"],
                    )
        except Exception as e:
            logger.error(f"加载项目失败: {e}")

        return None

    def save_project(self, project: Project):
        """
        保存项目

        Args:
            project: 项目对象
        """
        project.updated_at = datetime.now().isoformat()

        with sqlite3.connect(project.db_path) as conn:
            cursor = conn.cursor()

            # 确保数据库架构已迁移
            self._migrate_database(cursor)

            cursor.execute("""
                INSERT OR REPLACE INTO project (
                    id, name, created_at, updated_at, status,
                    total_pages, processed_pages, current_step,
                    window_size, stride, min_overlap,
                    whoosh_weight, simhash_weight,
                    high_threshold, medium_threshold, low_threshold,
                    total_matches, high_confidence_count,
                    medium_confidence_count, low_confidence_count
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                1, project.name, project.created_at, project.updated_at,
                project.status.value, project.total_pages, project.processed_pages,
                project.current_step, project.window_size, project.stride,
                project.min_overlap, project.whoosh_weight, project.simhash_weight,
                project.high_threshold, project.medium_threshold, project.low_threshold,
                project.total_matches, project.high_confidence_count,
                project.medium_confidence_count, project.low_confidence_count,
            ))

            conn.commit()

    def _migrate_database(self, cursor: sqlite3.Cursor):
        """
        迁移数据库架构，添加缺失的列

        Args:
            cursor: 数据库游标
        """
        # 获取现有列
        cursor.execute("PRAGMA table_info(project)")
        existing_columns = {row[1] for row in cursor.fetchall()}

        # 需要添加的新列及其默认值
        new_columns = [
            ("high_threshold", "REAL DEFAULT 0.9"),
            ("medium_threshold", "REAL DEFAULT 0.6"),
            ("low_threshold", "REAL DEFAULT 0.35"),
        ]

        for column_name, column_def in new_columns:
            if column_name not in existing_columns:
                try:
                    cursor.execute(f"ALTER TABLE project ADD COLUMN {column_name} {column_def}")
                    logger.info(f"数据库迁移: 添加列 {column_name}")
                except sqlite3.OperationalError as e:
                    # 列可能已存在（并发情况）
                    logger.debug(f"添加列 {column_name} 时出错（可能已存在）: {e}")

    def delete_project(self, project: Project):
        """
        删除项目

        Args:
            project: 项目对象
        """
        import shutil
        if os.path.exists(project.project_dir):
            shutil.rmtree(project.project_dir)

    def _init_database(self, project: Project):
        """
        初始化项目数据库

        Args:
            project: 项目对象
        """
        with sqlite3.connect(project.db_path) as conn:
            cursor = conn.cursor()

            # 项目表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS project (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'new',
                    total_pages INTEGER DEFAULT 0,
                    processed_pages INTEGER DEFAULT 0,
                    current_step TEXT,
                    window_size INTEGER DEFAULT 60,
                    stride INTEGER DEFAULT 30,
                    min_overlap INTEGER DEFAULT 6,
                    whoosh_weight REAL DEFAULT 0.6,
                    simhash_weight REAL DEFAULT 0.4,
                    high_threshold REAL DEFAULT 0.9,
                    medium_threshold REAL DEFAULT 0.6,
                    low_threshold REAL DEFAULT 0.35,
                    total_matches INTEGER DEFAULT 0,
                    high_confidence_count INTEGER DEFAULT 0,
                    medium_confidence_count INTEGER DEFAULT 0,
                    low_confidence_count INTEGER DEFAULT 0
                )
            """)

            # 文档表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,  -- 'source' 或 'target'
                    name TEXT NOT NULL,
                    path TEXT NOT NULL,
                    file_hash TEXT,
                    page_count INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'pending',
                    added_at TEXT NOT NULL,
                    processed_at TEXT
                )
            """)

            # OCR缓存表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ocr_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL,
                    page_num INTEGER NOT NULL,
                    text TEXT,
                    lines_json TEXT,  -- JSON格式的行信息（含坐标）
                    confidence REAL,
                    processed_at TEXT,
                    FOREIGN KEY (document_id) REFERENCES documents(id),
                    UNIQUE (document_id, page_num)
                )
            """)

            # 匹配结果表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS matches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_doc_id INTEGER NOT NULL,
                    source_page INTEGER NOT NULL,
                    source_start INTEGER,
                    source_end INTEGER,
                    source_text TEXT NOT NULL,
                    target_doc_id INTEGER NOT NULL,
                    target_page INTEGER NOT NULL,
                    target_text TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    match_type TEXT,
                    scores_json TEXT,  -- JSON格式的各索引得分
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (source_doc_id) REFERENCES documents(id),
                    FOREIGN KEY (target_doc_id) REFERENCES documents(id)
                )
            """)

            # 创建索引
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_ocr_doc_page
                ON ocr_cache(document_id, page_num)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_matches_source
                ON matches(source_doc_id, source_page)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_matches_confidence
                ON matches(confidence DESC)
            """)

            conn.commit()

    @staticmethod
    def compute_file_hash(file_path: str) -> str:
        """
        计算文件哈希值

        Args:
            file_path: 文件路径

        Returns:
            SHA256哈希值
        """
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def get_document_hashes(self, project: Project) -> Dict[int, str]:
        """
        获取项目中所有文档的哈希值

        Args:
            project: 项目对象

        Returns:
            文档ID到哈希值的映射
        """
        result = {}
        try:
            with sqlite3.connect(project.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, file_hash FROM documents WHERE file_hash IS NOT NULL")
                for row in cursor.fetchall():
                    result[row[0]] = row[1]
        except Exception as e:
            logger.error(f"获取文档哈希失败: {e}")
        return result

    def get_indexed_document_hashes(self, project: Project) -> Dict[int, str]:
        """
        获取已索引文档的哈希值（从索引元数据中）

        Args:
            project: 项目对象

        Returns:
            文档ID到哈希值的映射
        """
        metadata_path = os.path.join(project.index_dir, "index_metadata.json")
        if os.path.exists(metadata_path):
            try:
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return {int(k): v for k, v in data.get('document_hashes', {}).items()}
            except Exception as e:
                logger.error(f"读取索引元数据失败: {e}")
        return {}

    def save_indexed_document_hashes(self, project: Project, hashes: Dict[int, str]):
        """
        保存已索引文档的哈希值到索引元数据

        Args:
            project: 项目对象
            hashes: 文档ID到哈希值的映射
        """
        os.makedirs(project.index_dir, exist_ok=True)
        metadata_path = os.path.join(project.index_dir, "index_metadata.json")
        try:
            # 读取现有元数据
            data = {}
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

            # 更新哈希值
            data['document_hashes'] = {str(k): v for k, v in hashes.items()}
            data['updated_at'] = datetime.now().isoformat()

            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存索引元数据失败: {e}")

    def update_indexed_document_hash(self, project: Project, doc_id: int, file_hash: str):
        """
        更新单个文档的索引哈希值

        Args:
            project: 项目对象
            doc_id: 文档ID
            file_hash: 文件哈希值
        """
        hashes = self.get_indexed_document_hashes(project)
        hashes[doc_id] = file_hash
        self.save_indexed_document_hashes(project, hashes)

    def remove_indexed_document_hash(self, project: Project, doc_id: int):
        """
        移除已删除文档的索引哈希值

        Args:
            project: 项目对象
            doc_id: 文档ID
        """
        hashes = self.get_indexed_document_hashes(project)
        if doc_id in hashes:
            del hashes[doc_id]
            self.save_indexed_document_hashes(project, hashes)

    def needs_reindex(self, project: Project, doc_id: int, current_hash: str) -> bool:
        """
        检查文档是否需要重新索引

        Args:
            project: 项目对象
            doc_id: 文档ID
            current_hash: 当前文件哈希值

        Returns:
            是否需要重新索引
        """
        indexed_hashes = self.get_indexed_document_hashes(project)
        stored_hash = indexed_hashes.get(doc_id)
        return stored_hash != current_hash

    def get_changed_documents(self, project: Project) -> Dict[str, List[int]]:
        """
        获取需要更新索引的文档

        Args:
            project: 项目对象

        Returns:
            包含三个列表的字典:
            - 'added': 新添加的文档ID列表
            - 'modified': 已修改的文档ID列表
            - 'deleted': 已删除的文档ID列表
        """
        current_hashes = self.get_document_hashes(project)
        indexed_hashes = self.get_indexed_document_hashes(project)

        current_ids = set(current_hashes.keys())
        indexed_ids = set(indexed_hashes.keys())

        # 新添加的文档
        added = list(current_ids - indexed_ids)

        # 已删除的文档
        deleted = list(indexed_ids - current_ids)

        # 已修改的文档（哈希值不同）
        modified = []
        for doc_id in current_ids & indexed_ids:
            if current_hashes[doc_id] != indexed_hashes[doc_id]:
                modified.append(doc_id)

        return {
            'added': added,
            'modified': modified,
            'deleted': deleted,
        }
