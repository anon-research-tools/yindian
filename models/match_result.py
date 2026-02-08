"""
匹配结果数据模型
"""
import sqlite3
import json
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict


class ConfidenceLevel(Enum):
    """置信度级别"""
    HIGH = "high"  # >= high_threshold (default 0.9)
    MEDIUM = "medium"  # >= medium_threshold (default 0.6)
    LOW = "low"  # >= low_threshold (default 0.35)

    @classmethod
    def from_score(
        cls,
        score: float,
        high_threshold: float = 0.9,
        medium_threshold: float = 0.6,
        low_threshold: float = 0.35
    ) -> "ConfidenceLevel":
        """根据分数确定级别

        Args:
            score: 置信度分数
            high_threshold: 高置信度阈值
            medium_threshold: 中置信度阈值
            low_threshold: 低置信度阈值

        Returns:
            置信度级别
        """
        if score >= high_threshold:
            return cls.HIGH
        elif score >= medium_threshold:
            return cls.MEDIUM
        else:
            return cls.LOW


@dataclass
class MatchResult:
    """匹配结果"""
    id: int = 0
    source_doc_id: int = 0
    source_page: int = 0
    source_start: int = 0
    source_end: int = 0
    source_text: str = ""
    target_doc_id: int = 0
    target_page: int = 0
    target_text: str = ""
    confidence: float = 0.0
    match_type: str = "whoosh"  # 'whoosh', 'simhash', 'combined'
    scores: Dict[str, float] = None
    created_at: str = ""

    # 关联信息（不存储到数据库）
    source_doc_name: str = ""
    target_doc_name: str = ""

    def __post_init__(self):
        if self.scores is None:
            self.scores = {}
        if not self.created_at:
            self.created_at = datetime.now().isoformat()

    @property
    def confidence_level(self) -> ConfidenceLevel:
        """置信度级别"""
        return ConfidenceLevel.from_score(self.confidence)

    @property
    def match_length(self) -> int:
        """计算匹配长度"""
        from difflib import SequenceMatcher
        matcher = SequenceMatcher(None, self.source_text, self.target_text)
        total = 0
        for block in matcher.get_matching_blocks():
            if block.size >= 3:
                total += block.size
        return total

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        d = asdict(self)
        d.pop("source_doc_name", None)
        d.pop("target_doc_name", None)
        return d

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "MatchResult":
        """从数据库行创建"""
        scores = {}
        if row["scores_json"]:
            try:
                scores = json.loads(row["scores_json"])
            except json.JSONDecodeError:
                pass

        return cls(
            id=row["id"],
            source_doc_id=row["source_doc_id"],
            source_page=row["source_page"],
            source_start=row["source_start"] or 0,
            source_end=row["source_end"] or 0,
            source_text=row["source_text"],
            target_doc_id=row["target_doc_id"],
            target_page=row["target_page"],
            target_text=row["target_text"],
            confidence=row["confidence"],
            match_type=row["match_type"] or "whoosh",
            scores=scores,
            created_at=row["created_at"],
        )


class MatchResultManager:
    """匹配结果管理器"""

    def __init__(self, db_path: str):
        """
        初始化匹配结果管理器

        Args:
            db_path: 项目数据库路径
        """
        self.db_path = db_path

    def add_match(self, match: MatchResult) -> MatchResult:
        """
        添加匹配结果

        Args:
            match: 匹配结果

        Returns:
            带ID的匹配结果
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO matches (
                    source_doc_id, source_page, source_start, source_end, source_text,
                    target_doc_id, target_page, target_text,
                    confidence, match_type, scores_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                match.source_doc_id, match.source_page, match.source_start, match.source_end,
                match.source_text, match.target_doc_id, match.target_page, match.target_text,
                match.confidence, match.match_type, json.dumps(match.scores),
                match.created_at,
            ))

            match.id = cursor.lastrowid
            conn.commit()

        return match

    def add_matches_batch(self, matches: List[MatchResult]):
        """
        批量添加匹配结果

        Args:
            matches: 匹配结果列表
        """
        if not matches:
            return

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.executemany("""
                INSERT INTO matches (
                    source_doc_id, source_page, source_start, source_end, source_text,
                    target_doc_id, target_page, target_text,
                    confidence, match_type, scores_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                (m.source_doc_id, m.source_page, m.source_start, m.source_end,
                 m.source_text, m.target_doc_id, m.target_page, m.target_text,
                 m.confidence, m.match_type, json.dumps(m.scores), m.created_at)
                for m in matches
            ])

            conn.commit()

    def get_matches_by_source_page(self, source_doc_id: int, source_page: int) -> List[MatchResult]:
        """
        获取指定原书页面的匹配结果

        Args:
            source_doc_id: 原书文档ID
            source_page: 页码

        Returns:
            匹配结果列表
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM matches
                WHERE source_doc_id = ? AND source_page = ?
                ORDER BY confidence DESC
            """, (source_doc_id, source_page))
            rows = cursor.fetchall()

            return [MatchResult.from_row(row) for row in rows]

    def get_all_matches(self, min_confidence: float = 0.0) -> List[MatchResult]:
        """
        获取所有匹配结果

        Args:
            min_confidence: 最小置信度

        Returns:
            匹配结果列表
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM matches
                WHERE confidence >= ?
                ORDER BY source_page, confidence DESC
            """, (min_confidence,))
            rows = cursor.fetchall()

        return [MatchResult.from_row(row) for row in rows]

    def get_matches_by_confidence(self, min_confidence: float = 0.0,
                                   limit: int = None) -> List[MatchResult]:
        """
        按置信度排序获取匹配结果

        Args:
            min_confidence: 最小置信度
            limit: 限制数量

        Returns:
            匹配结果列表
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            if limit:
                query = """
                    SELECT * FROM matches
                    WHERE confidence >= ?
                    ORDER BY confidence DESC
                    LIMIT ?
                """
                cursor.execute(query, (min_confidence, int(limit)))
            else:
                query = """
                    SELECT * FROM matches
                    WHERE confidence >= ?
                    ORDER BY confidence DESC
                """
                cursor.execute(query, (min_confidence,))

            rows = cursor.fetchall()
            return [MatchResult.from_row(row) for row in rows]

    def get_match_statistics(
        self,
        high_threshold: float = 0.9,
        medium_threshold: float = 0.6,
        low_threshold: float = 0.35
    ) -> Dict[str, Any]:
        """
        获取匹配统计信息

        Args:
            high_threshold: 高置信度阈值
            medium_threshold: 中置信度阈值
            low_threshold: 低置信度阈值

        Returns:
            统计信息字典
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # 总数
            cursor.execute("SELECT COUNT(*) FROM matches")
            total = cursor.fetchone()[0]

            # 高置信度
            cursor.execute("SELECT COUNT(*) FROM matches WHERE confidence >= ?", (high_threshold,))
            high = cursor.fetchone()[0]

            # 中置信度
            cursor.execute(
                "SELECT COUNT(*) FROM matches WHERE confidence >= ? AND confidence < ?",
                (medium_threshold, high_threshold)
            )
            medium = cursor.fetchone()[0]

            # 低置信度
            cursor.execute(
                "SELECT COUNT(*) FROM matches WHERE confidence >= ? AND confidence < ?",
                (low_threshold, medium_threshold)
            )
            low = cursor.fetchone()[0]

            # 按匹配类型统计
            cursor.execute("""
                SELECT match_type, COUNT(*) as count
                FROM matches
                GROUP BY match_type
            """)
            type_counts = {row[0]: row[1] for row in cursor.fetchall()}

            return {
                "total": total,
                "high_confidence": high,
                "medium_confidence": medium,
                "low_confidence": low,
                "by_type": type_counts,
            }

    def clear_matches(self):
        """清除所有匹配结果"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM matches")
            conn.commit()

    def get_unique_source_pages(self) -> List[int]:
        """
        获取有匹配的原书页码列表

        Returns:
            页码列表
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT DISTINCT source_page
                FROM matches
                ORDER BY source_page
            """)
            pages = [row[0] for row in cursor.fetchall()]

            return pages
