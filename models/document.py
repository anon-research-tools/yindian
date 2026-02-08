"""
文档数据模型
管理PDF文档信息
"""
import os
import sqlite3
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict


class DocumentType(Enum):
    """文档类型"""
    SOURCE = "source"  # 原书（待匹配）
    TARGET = "target"  # 古籍（匹配目标）


class DocumentStatus(Enum):
    """文档处理状态"""
    PENDING = "pending"  # 待处理
    EXTRACTING = "extracting"  # 提取中
    OCR_RUNNING = "ocr_running"  # OCR中
    COMPLETED = "completed"  # 完成
    ERROR = "error"  # 出错


@dataclass
class Document:
    """文档模型"""
    id: int = 0
    type: DocumentType = DocumentType.TARGET
    name: str = ""
    path: str = ""
    file_hash: str = ""
    page_count: int = 0
    status: DocumentStatus = DocumentStatus.PENDING
    added_at: str = ""
    processed_at: str = ""

    def __post_init__(self):
        if not self.added_at:
            self.added_at = datetime.now().isoformat()

    @property
    def display_name(self) -> str:
        """显示名称"""
        return os.path.basename(self.path) if self.path else self.name

    def get_pdf_file_url(self, page: int = 1) -> str:
        """
        生成带页码的PDF链接

        Args:
            page: 页码，默认为1

        Returns:
            file:// 格式的PDF链接，带页码参数
        """
        if self.path and os.path.exists(self.path):
            # 确保路径是绝对路径
            abs_path = os.path.abspath(self.path)
            return f"file://{abs_path}#page={page}"
        return ""

    def get_pdf_display_name(self, max_length: int = 12) -> str:
        """
        获取PDF的简短显示名称

        Args:
            max_length: 最大长度

        Returns:
            简短的显示名称，超长时会截断并添加省略号
        """
        name = self.display_name.replace('.pdf', '').replace('.PDF', '')
        if len(name) > max_length:
            return name[:max_length] + '...'
        return name

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        d = asdict(self)
        d["type"] = self.type.value
        d["status"] = self.status.value
        return d

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Document":
        """从字典创建"""
        d = d.copy()
        d["type"] = DocumentType(d.get("type", "target"))
        d["status"] = DocumentStatus(d.get("status", "pending"))
        return cls(**d)

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Document":
        """从数据库行创建"""
        return cls(
            id=row["id"],
            type=DocumentType(row["type"]),
            name=row["name"],
            path=row["path"],
            file_hash=row["file_hash"] or "",
            page_count=row["page_count"],
            status=DocumentStatus(row["status"]),
            added_at=row["added_at"],
            processed_at=row["processed_at"] or "",
        )


class DocumentManager:
    """文档管理器"""

    def __init__(self, db_path: str):
        """
        初始化文档管理器

        Args:
            db_path: 项目数据库路径
        """
        self.db_path = db_path

    def add_document(self, doc: Document) -> Document:
        """
        添加文档

        Args:
            doc: 文档对象

        Returns:
            带ID的文档对象
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO documents (type, name, path, file_hash, page_count, status, added_at, processed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                doc.type.value, doc.name, doc.path, doc.file_hash,
                doc.page_count, doc.status.value, doc.added_at, doc.processed_at,
            ))

            doc.id = cursor.lastrowid
            conn.commit()

        return doc

    def update_document(self, doc: Document):
        """
        更新文档

        Args:
            doc: 文档对象
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE documents SET
                    type = ?, name = ?, path = ?, file_hash = ?,
                    page_count = ?, status = ?, processed_at = ?
                WHERE id = ?
            """, (
                doc.type.value, doc.name, doc.path, doc.file_hash,
                doc.page_count, doc.status.value, doc.processed_at, doc.id,
            ))

            conn.commit()

    def delete_document(self, doc_id: int):
        """
        删除文档

        Args:
            doc_id: 文档ID
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # 删除关联的OCR缓存
            cursor.execute("DELETE FROM ocr_cache WHERE document_id = ?", (doc_id,))

            # 删除关联的匹配结果
            cursor.execute("DELETE FROM matches WHERE source_doc_id = ? OR target_doc_id = ?",
                           (doc_id, doc_id))

            # 删除文档
            cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))

            conn.commit()

    def get_document(self, doc_id: int) -> Optional[Document]:
        """
        获取文档

        Args:
            doc_id: 文档ID

        Returns:
            文档对象
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
            row = cursor.fetchone()

            if row:
                return Document.from_row(row)
            return None

    def get_documents_by_type(self, doc_type: DocumentType) -> List[Document]:
        """
        按类型获取文档列表

        Args:
            doc_type: 文档类型

        Returns:
            文档列表
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute(
                "SELECT * FROM documents WHERE type = ? ORDER BY added_at",
                (doc_type.value,)
            )
            rows = cursor.fetchall()

            return [Document.from_row(row) for row in rows]

    def get_all_documents(self) -> List[Document]:
        """
        获取所有文档

        Returns:
            文档列表
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM documents ORDER BY type, added_at")
            rows = cursor.fetchall()

            return [Document.from_row(row) for row in rows]

    def get_source_documents(self) -> List[Document]:
        """获取原书文档列表"""
        return self.get_documents_by_type(DocumentType.SOURCE)

    def get_target_documents(self) -> List[Document]:
        """获取古籍文档列表"""
        return self.get_documents_by_type(DocumentType.TARGET)

    def has_document_with_hash(self, file_hash: str) -> bool:
        """
        检查是否存在指定哈希的文档

        Args:
            file_hash: 文件哈希

        Returns:
            是否存在
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM documents WHERE file_hash = ?", (file_hash,))
            count = cursor.fetchone()[0]

            return count > 0

    def get_total_page_count(self, doc_type: DocumentType = None) -> int:
        """
        获取总页数

        Args:
            doc_type: 文档类型，None表示所有

        Returns:
            总页数
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            if doc_type:
                cursor.execute(
                    "SELECT COALESCE(SUM(page_count), 0) FROM documents WHERE type = ?",
                    (doc_type.value,)
                )
            else:
                cursor.execute("SELECT COALESCE(SUM(page_count), 0) FROM documents")

            count = cursor.fetchone()[0]
            return count
