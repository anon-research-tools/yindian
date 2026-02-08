"""
SimHash指纹索引模块
用于快速检测近似重复文本，容忍OCR错误
复用自原项目 src/index/simhash_index.py
"""
import os
import json
import hashlib
from typing import List, Dict, Optional, Any, Set, DefaultDict, Tuple
from collections import defaultdict


class SimHash:
    """SimHash实现"""

    bits: int

    def __init__(self, bits: int = 64) -> None:
        self.bits = bits

    def _get_features(self, text: str, n: int = 3) -> List[str]:
        """提取N-gram特征"""
        text = ''.join(text.split())
        features: List[str] = []
        for i in range(len(text) - n + 1):
            features.append(text[i:i+n])
        return features

    def _hash_feature(self, feature: str) -> int:
        """计算特征的hash值"""
        h: str = hashlib.md5(feature.encode('utf-8')).hexdigest()
        return int(h, 16)

    def compute(self, text: str) -> int:
        """计算文本的SimHash值"""
        features: List[str] = self._get_features(text)
        if not features:
            return 0

        v: List[int] = [0] * self.bits

        for feature in features:
            h: int = self._hash_feature(feature)
            for i in range(self.bits):
                if h & (1 << i):
                    v[i] += 1
                else:
                    v[i] -= 1

        fingerprint: int = 0
        for i in range(self.bits):
            if v[i] > 0:
                fingerprint |= (1 << i)

        return fingerprint

    def distance(self, hash1: int, hash2: int) -> int:
        """计算汉明距离"""
        x: int = hash1 ^ hash2
        count: int = 0
        while x:
            count += 1
            x &= x - 1
        return count

    def similarity(self, hash1: int, hash2: int) -> float:
        """计算相似度（0-1）"""
        dist: int = self.distance(hash1, hash2)
        return 1 - dist / self.bits


class SimHashIndex:
    """SimHash索引"""

    index_dir: str
    threshold: int
    simhash: SimHash
    documents: Dict[str, Dict[str, Any]]
    buckets: DefaultDict[Tuple[int, int], List[str]]

    def __init__(self, index_dir: str, threshold: int = 6) -> None:
        """
        初始化SimHash索引

        Args:
            index_dir: 索引目录
            threshold: 汉明距离阈值
        """
        self.index_dir = index_dir
        self.threshold = threshold
        self.simhash = SimHash()
        self.documents = {}  # doc_id -> {hash, pdf_id, page, content}
        self.buckets = defaultdict(list)  # bucket -> [doc_ids]

    def _get_bucket_keys(self, hash_value: int, num_bands: int = 4) -> List[Tuple[int, int]]:
        """获取用于LSH的bucket keys"""
        band_size: int = 64 // num_bands
        keys: List[Tuple[int, int]] = []
        for i in range(num_bands):
            band: int = (hash_value >> (i * band_size)) & ((1 << band_size) - 1)
            keys.append((i, band))
        return keys

    def add_document(self, doc_id: str, pdf_id: int, page: int, content: str) -> None:
        """添加文档到索引"""
        hash_value: int = self.simhash.compute(content)

        self.documents[doc_id] = {
            'hash': hash_value,
            'pdf_id': pdf_id,
            'page': page,
            'content': content,
        }

        # 添加到LSH buckets
        for key in self._get_bucket_keys(hash_value):
            self.buckets[key].append(doc_id)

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
        doc_count: int = 0

        for doc in docs:
            pdf_id: int = doc.get("pdf_id", 0)
            page_num: int = doc.get("page", 0)
            content: str = doc.get("text", "").strip()

            if not content:
                continue

            content = ''.join(content.split())

            # 滑动窗口分块
            added: bool = False
            for i in range(0, max(1, len(content) - window_size + 1), stride):
                chunk: str = content[i:i + window_size]
                if len(chunk) >= 10:
                    doc_id: str = f"pdf{pdf_id:03d}_p{page_num}_c{i}"
                    self.add_document(doc_id, pdf_id, page_num, chunk)
                    doc_count += 1
                    added = True

            # 短内容
            if not added and len(content) >= 10:
                doc_id = f"pdf{pdf_id:03d}_p{page_num}_c0"
                self.add_document(doc_id, pdf_id, page_num, content)
                doc_count += 1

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
        content: str = ''.join(text.split())

        if not content:
            return 0

        count: int = 0
        added: bool = False

        for i in range(0, max(1, len(content) - window_size + 1), stride):
            chunk: str = content[i:i + window_size]
            if len(chunk) >= 10:
                doc_id: str = f"pdf{pdf_id:03d}_p{page_num}_c{i}"
                self.add_document(doc_id, pdf_id, page_num, chunk)
                count += 1
                added = True

        if not added and len(content) >= 10:
            doc_id = f"pdf{pdf_id:03d}_p{page_num}_c0"
            self.add_document(doc_id, pdf_id, page_num, content)
            count += 1

        return count

    def query(self, text: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        查询相似文本

        Args:
            text: 查询文本
            top_k: 返回结果数

        Returns:
            相似文档列表
        """
        query_hash: int = self.simhash.compute(text)

        # 使用LSH找候选
        candidates: Set[str] = set()
        for key in self._get_bucket_keys(query_hash):
            candidates.update(self.buckets.get(key, []))

        # 计算距离并排序
        results: List[Dict[str, Any]] = []
        for doc_id in candidates:
            doc: Dict[str, Any] = self.documents[doc_id]
            dist: int = self.simhash.distance(query_hash, doc['hash'])

            if dist <= self.threshold:
                results.append({
                    'doc_id': doc_id,
                    'pdf_id': doc['pdf_id'],
                    'page': doc['page'],
                    'content': doc['content'],
                    'distance': dist,
                    'similarity': 1 - dist / 64,
                })

        results.sort(key=lambda x: x['distance'])
        return results[:top_k]

    def save(self, path: Optional[str] = None) -> None:
        """保存索引"""
        if path is None:
            os.makedirs(self.index_dir, exist_ok=True)
            path = os.path.join(self.index_dir, 'simhash_index.json')

        data: Dict[str, Any] = {
            'threshold': self.threshold,
            'documents': self.documents,
        }

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)

    def load(self, path: Optional[str] = None) -> bool:
        """加载索引"""
        if path is None:
            path = os.path.join(self.index_dir, 'simhash_index.json')

        if not os.path.exists(path):
            return False

        with open(path, 'r', encoding='utf-8') as f:
            data: Dict[str, Any] = json.load(f)

        self.threshold = data['threshold']
        self.documents = data['documents']

        # 重建buckets
        self.buckets = defaultdict(list)
        for doc_id, doc in self.documents.items():
            for key in self._get_bucket_keys(doc['hash']):
                self.buckets[key].append(doc_id)

        return True

    def clear(self) -> None:
        """清空索引"""
        self.documents.clear()
        self.buckets.clear()

        # 删除索引文件
        path: str = os.path.join(self.index_dir, 'simhash_index.json')
        if os.path.exists(path):
            os.remove(path)

    def get_document_count(self) -> int:
        """获取索引中的文档数"""
        return len(self.documents)

    def has_page(self, pdf_id: int, page: int) -> bool:
        """
        检查指定页面是否存在于索引中

        Args:
            pdf_id: PDF文档ID
            page: 页码

        Returns:
            是否存在
        """
        doc_id_prefix: str = f"pdf{pdf_id:03d}_p{page}_"
        for doc_id in self.documents:
            if doc_id.startswith(doc_id_prefix):
                return True
        return False

    def delete_page(self, pdf_id: int, page: int) -> int:
        """
        删除指定页面的所有索引条目

        Args:
            pdf_id: PDF文档ID
            page: 页码

        Returns:
            删除的文档数
        """
        doc_id_prefix: str = f"pdf{pdf_id:03d}_p{page}_"
        to_delete: List[str] = [doc_id for doc_id in self.documents if doc_id.startswith(doc_id_prefix)]

        for doc_id in to_delete:
            doc: Dict[str, Any] = self.documents[doc_id]
            # 从LSH buckets中删除
            for key in self._get_bucket_keys(doc['hash']):
                if doc_id in self.buckets.get(key, []):
                    self.buckets[key].remove(doc_id)
            # 从documents中删除
            del self.documents[doc_id]

        return len(to_delete)

    def delete_document(self, pdf_id: int) -> int:
        """
        删除指定文档的所有索引条目

        Args:
            pdf_id: PDF文档ID

        Returns:
            删除的文档数
        """
        doc_id_prefix: str = f"pdf{pdf_id:03d}_"
        to_delete: List[str] = [doc_id for doc_id in self.documents if doc_id.startswith(doc_id_prefix)]

        for doc_id in to_delete:
            doc: Dict[str, Any] = self.documents[doc_id]
            # 从LSH buckets中删除
            for key in self._get_bucket_keys(doc['hash']):
                if doc_id in self.buckets.get(key, []):
                    self.buckets[key].remove(doc_id)
            # 从documents中删除
            del self.documents[doc_id]

        return len(to_delete)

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

    def get_indexed_pdf_ids(self) -> List[int]:
        """
        获取所有已索引的PDF ID列表

        Returns:
            PDF ID列表
        """
        pdf_ids: Set[int] = set()
        for doc_id in self.documents:
            # doc_id格式: pdf{pdf_id:03d}_p{page}_c{chunk_id}
            if doc_id.startswith("pdf"):
                try:
                    pdf_id_value: int = int(doc_id[3:6])
                    pdf_ids.add(pdf_id_value)
                except ValueError:
                    continue
        return sorted(pdf_ids)

    def get_indexed_pages(self, pdf_id: int) -> List[int]:
        """
        获取指定文档已索引的页面列表

        Args:
            pdf_id: PDF文档ID

        Returns:
            页码列表
        """
        pages: Set[int] = set()
        doc_id_prefix: str = f"pdf{pdf_id:03d}_"
        for doc_id, doc in self.documents.items():
            if doc_id.startswith(doc_id_prefix):
                pages.add(doc['page'])
        return sorted(pages)
