"""
Whoosh精确文本索引模块
用于快速全文检索
复用自原项目 src/index/whoosh_index.py
"""
import os
from typing import List, Dict, Optional, Any, Generator
from whoosh.index import create_in, open_dir, exists_in, Index
from whoosh.fields import Schema, TEXT, ID, NUMERIC, STORED
from whoosh.analysis import Tokenizer, Token
from whoosh.qparser import QueryParser, OrGroup
from whoosh import scoring

from .logging_config import get_logger

logger = get_logger("whoosh_index")


class ChineseCharTokenizer(Tokenizer):
    """单字分词器 - 适合古籍"""

    def __call__(
        self,
        value: str,
        positions: bool = False,
        chars: bool = False,
        keeporiginal: bool = False,
        removestops: bool = True,
        start_pos: int = 0,
        start_char: int = 0,
        mode: str = '',
        **kwargs: Any
    ) -> Generator[Token, None, None]:
        pos = start_pos
        for i, char in enumerate(value):
            if char.strip():
                t = Token(positions, chars, removestops=removestops, mode=mode)
                t.text = char
                t.pos = pos
                t.startchar = start_char + i
                t.endchar = start_char + i + 1
                yield t
                pos += 1


class NgramTokenizer(Tokenizer):
    """N-gram分词器"""

    min_n: int
    max_n: int

    def __init__(self, min_n: int = 2, max_n: int = 4) -> None:
        self.min_n = min_n
        self.max_n = max_n

    def __call__(self, value: str, **kwargs: Any) -> Generator[Token, None, None]:
        text = ''.join(value.split())
        pos = 0
        for n in range(self.min_n, self.max_n + 1):
            for i in range(len(text) - n + 1):
                t = Token()
                t.text = text[i:i+n]
                t.pos = pos
                t.startchar = i
                t.endchar = i + n
                yield t
                pos += 1


def get_schema() -> Schema:
    """获取索引Schema"""
    return Schema(
        doc_id=ID(stored=True, unique=True),
        pdf_id=NUMERIC(stored=True),  # PDF文档ID
        page=NUMERIC(stored=True),  # 页码
        chunk_id=NUMERIC(stored=True),  # 块ID
        content=TEXT(analyzer=ChineseCharTokenizer(), stored=True),
        content_ngram=TEXT(analyzer=NgramTokenizer(2, 4)),
    )


class WhooshIndex:
    """Whoosh索引管理器"""

    index_dir: str
    schema: Schema
    index: Optional[Index]

    def __init__(self, index_dir: str) -> None:
        """
        初始化索引管理器

        Args:
            index_dir: 索引目录
        """
        self.index_dir = index_dir
        self.schema = get_schema()
        self.index = None

    def create_index(self) -> Index:
        """创建新索引"""
        os.makedirs(self.index_dir, exist_ok=True)
        self.index = create_in(self.index_dir, self.schema)
        return self.index

    def open_index(self) -> Optional[Index]:
        """打开现有索引"""
        if exists_in(self.index_dir):
            self.index = open_dir(self.index_dir)
            return self.index
        return None

    def get_or_create_index(self) -> Index:
        """获取或创建索引"""
        idx: Optional[Index] = self.open_index()
        if idx is None:
            idx = self.create_index()
        return idx

    def clear_index(self) -> None:
        """清空索引"""
        import shutil
        if os.path.exists(self.index_dir):
            shutil.rmtree(self.index_dir)
        self.index = None

    def build_from_docs(
        self,
        docs: List[Dict[str, Any]],
        window_size: int = 60,
        stride: int = 30
    ) -> int:
        """
        从文档列表构建索引

        Args:
            docs: 文档列表，每个文档包含 pdf_id, page, text
            window_size: 滑动窗口大小
            stride: 滑动步长

        Returns:
            索引文档数
        """
        idx: Index = self.get_or_create_index()
        writer: Any = idx.writer()

        doc_count: int = 0

        for doc in docs:
            pdf_id: int = doc.get("pdf_id", 0)
            page_num: int = doc.get("page", 0)
            content: str = doc.get("text", "").strip()

            if not content:
                continue

            # 去除空白
            content = ''.join(content.split())

            # 滑动窗口分块
            chunks: List[tuple[int, str]] = []
            for i in range(0, max(1, len(content) - window_size + 1), stride):
                chunk: str = content[i:i + window_size]
                if len(chunk) >= 10:
                    chunks.append((i, chunk))

            if not chunks and len(content) >= 10:
                chunks = [(0, content)]

            # 添加到索引
            for chunk_id, (start_pos, chunk) in enumerate(chunks):
                doc_id: str = f"pdf{pdf_id:03d}_p{page_num}_c{chunk_id}"
                writer.add_document(
                    doc_id=doc_id,
                    pdf_id=pdf_id,
                    page=page_num,
                    chunk_id=chunk_id,
                    content=chunk,
                    content_ngram=chunk,
                )
                doc_count += 1

        writer.commit()

        return doc_count

    def add_document_text(
        self,
        pdf_id: int,
        page_num: int,
        text: str,
        window_size: int = 60,
        stride: int = 30
    ) -> int:
        """
        添加单个文档的文本

        Args:
            pdf_id: PDF文档ID
            page_num: 页码
            text: 文本内容
            window_size: 滑动窗口大小
            stride: 滑动步长

        Returns:
            添加的块数
        """
        idx: Index = self.get_or_create_index()
        writer: Any = idx.writer()

        content: str = ''.join(text.split())

        if not content:
            writer.commit()
            return 0

        chunks: List[tuple[int, str]] = []
        for i in range(0, max(1, len(content) - window_size + 1), stride):
            chunk: str = content[i:i + window_size]
            if len(chunk) >= 10:
                chunks.append((i, chunk))

        if not chunks and len(content) >= 10:
            chunks = [(0, content)]

        for chunk_id, (start_pos, chunk) in enumerate(chunks):
            doc_id: str = f"pdf{pdf_id:03d}_p{page_num}_c{chunk_id}"
            writer.add_document(
                doc_id=doc_id,
                pdf_id=pdf_id,
                page=page_num,
                chunk_id=chunk_id,
                content=chunk,
                content_ngram=chunk,
            )

        writer.commit()

        return len(chunks)

    def search(self, query_text: str, top_k: int = 10, fast_mode: bool = True) -> List[Dict[str, Any]]:
        """
        搜索

        Args:
            query_text: 查询文本
            top_k: 返回结果数
            fast_mode: 快速模式，使用采样N-gram

        Returns:
            搜索结果列表
        """
        if self.index is None:
            self.open_index()

        if self.index is None:
            return []

        # 修复: Whoosh在某些top_k值时会hang，使用最小值10
        actual_top_k: int = max(top_k, 10)

        results: List[Dict[str, Any]] = []

        with self.index.searcher(weighting=scoring.BM25F()) as searcher:
            # 去除空白
            query_text = ''.join(query_text.split())

            if fast_mode and len(query_text) > 20:
                # 快速模式：只使用部分关键N-gram (4-gram)
                # 限制最多12个ngram以避免Whoosh的Or查询bug
                ngrams: List[str] = []
                step: int = max(1, len(query_text) // 8)
                for i in range(0, len(query_text) - 3, step):
                    ngrams.append(query_text[i:i+4])

                # 加上首尾4-gram
                if query_text[:4] not in ngrams:
                    ngrams.insert(0, query_text[:4])
                if len(query_text) >= 4 and query_text[-4:] not in ngrams:
                    ngrams.append(query_text[-4:])

                if len(ngrams) > 12:
                    ngrams = ngrams[:12]

                from whoosh.query import Or, Term
                terms: List[Any] = [Term("content_ngram", ng) for ng in ngrams]
                query: Any = Or(terms)
            else:
                parser: QueryParser = QueryParser("content_ngram", self.schema, group=OrGroup)
                query = parser.parse(query_text)

            try:
                hits: Any = searcher.search(query, limit=actual_top_k)

                for hit in hits:
                    results.append({
                        'doc_id': hit['doc_id'],
                        'pdf_id': hit['pdf_id'],
                        'page': hit['page'],
                        'content': hit['content'],
                        'score': hit.score,
                    })
            except Exception as e:
                logger.error(f"搜索错误: {e}")

        return results[:top_k]

    def get_document_count(self) -> int:
        """获取索引中的文档数"""
        if self.index is None:
            self.open_index()

        if self.index is None:
            return 0

        return self.index.doc_count()

    def has_page(self, pdf_id: int, page: int) -> bool:
        """
        检查指定页面是否存在于索引中

        Args:
            pdf_id: PDF文档ID
            page: 页码

        Returns:
            是否存在
        """
        if self.index is None:
            self.open_index()

        if self.index is None:
            return False

        with self.index.searcher() as searcher:
            from whoosh.query import And, Term, NumericRange
            # 查找第一个chunk以判断页面是否已索引
            doc_id_prefix: str = f"pdf{pdf_id:03d}_p{page}_c0"
            results: Any = searcher.search(Term("doc_id", doc_id_prefix), limit=1)
            return len(results) > 0

    def delete_page(self, pdf_id: int, page: int) -> int:
        """
        删除指定页面的所有索引条目

        Args:
            pdf_id: PDF文档ID
            page: 页码

        Returns:
            删除的文档数
        """
        if self.index is None:
            self.open_index()

        if self.index is None:
            return 0

        # 获取所有匹配的doc_id
        doc_id_prefix: str = f"pdf{pdf_id:03d}_p{page}_"
        deleted_count: int = 0

        with self.index.searcher() as searcher:
            # 找到所有属于该页面的文档
            from whoosh.query import Prefix
            query: Any = Prefix("doc_id", doc_id_prefix)
            results: Any = searcher.search(query, limit=None)
            doc_ids: List[str] = [hit['doc_id'] for hit in results]

        if doc_ids:
            writer: Any = self.index.writer()
            for doc_id in doc_ids:
                writer.delete_by_term('doc_id', doc_id)
                deleted_count += 1
            writer.commit()

        return deleted_count

    def delete_document(self, pdf_id: int) -> int:
        """
        删除指定文档的所有索引条目

        Args:
            pdf_id: PDF文档ID

        Returns:
            删除的文档数
        """
        if self.index is None:
            self.open_index()

        if self.index is None:
            return 0

        # 获取所有匹配的doc_id
        doc_id_prefix: str = f"pdf{pdf_id:03d}_"
        deleted_count: int = 0

        with self.index.searcher() as searcher:
            from whoosh.query import Prefix
            query: Any = Prefix("doc_id", doc_id_prefix)
            results: Any = searcher.search(query, limit=None)
            doc_ids: List[str] = [hit['doc_id'] for hit in results]

        if doc_ids:
            writer: Any = self.index.writer()
            for doc_id in doc_ids:
                writer.delete_by_term('doc_id', doc_id)
                deleted_count += 1
            writer.commit()

        return deleted_count

    def update_document(
        self,
        pdf_id: int,
        page: int,
        text: str,
        window_size: int = 60,
        stride: int = 30
    ) -> int:
        """
        更新或添加单个文档页面的索引

        Args:
            pdf_id: 文档ID
            page: 页码
            text: 文本内容
            window_size: 滑动窗口大小
            stride: 步长

        Returns:
            添加的块数
        """
        # 先删除该页面的旧索引
        self.delete_page(pdf_id, page)

        # 添加新索引
        return self.add_document_text(pdf_id, page, text, window_size, stride)

    def get_indexed_pages(self, pdf_id: int) -> List[int]:
        """
        获取指定文档已索引的页面列表

        Args:
            pdf_id: PDF文档ID

        Returns:
            页码列表
        """
        if self.index is None:
            self.open_index()

        if self.index is None:
            return []

        pages: set[int] = set()
        doc_id_prefix: str = f"pdf{pdf_id:03d}_"

        with self.index.searcher() as searcher:
            from whoosh.query import Prefix
            query: Any = Prefix("doc_id", doc_id_prefix)
            results: Any = searcher.search(query, limit=None)
            for hit in results:
                pages.add(hit['page'])

        return sorted(pages)
