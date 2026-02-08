"""
多策略融合匹配模块

本模块实现古籍文本的多策略融合匹配功能，结合Whoosh全文索引和SimHash
局部敏感哈希两种技术进行相似文本检索。

核心功能:
    - 多策略索引构建（Whoosh + SimHash）
    - 滑动窗口文本匹配
    - 智能置信度融合计算
    - 并行匹配加速
    - 增量索引更新

技术特点:
    - Whoosh索引：基于BM25的全文检索，适合精确匹配
    - SimHash索引：局部敏感哈希，适合模糊匹配和变体检测
    - 加权融合：根据两种索引的结果智能计算综合置信度

使用示例:
    >>> from core.matcher import MultiStrategyMatcher
    >>> matcher = MultiStrategyMatcher("./index_dir")
    >>> matcher.build_indexes(docs, window_size=60, stride=30)
    >>> results = matcher.match_text("待匹配的古籍文本")
    >>> for r in results:
    ...     print(f"匹配: {r.target_text}, 置信度: {r.confidence:.2%}")

模块常量:
    MIN_MATCH_LENGTH: 最小匹配文本长度（默认5字符）
    DEFAULT_HIGH_CONFIDENCE: 高置信度阈值（默认0.9）
    DEFAULT_MEDIUM_CONFIDENCE: 中置信度阈值（默认0.6）
    DEFAULT_LOW_CONFIDENCE: 低置信度阈值（默认0.35）

复用自原项目 src/match/matcher.py
"""
import os
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Optional, Callable, Any, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict

from .normalizer import get_normalizer
from .whoosh_index import WhooshIndex
from .simhash_index import SimHashIndex


# 匹配参数
MIN_MATCH_LENGTH = 5

# 默认置信度阈值
DEFAULT_HIGH_CONFIDENCE = 0.9
DEFAULT_MEDIUM_CONFIDENCE = 0.6
DEFAULT_LOW_CONFIDENCE = 0.35


@dataclass
class MatchResult:
    """
    匹配结果数据类

    存储单次文本匹配的完整信息，包括源文本位置、目标文本位置、
    匹配置信度和各策略得分。

    Attributes:
        source_page: 源文档页码（从1开始）
        source_start: 源文本在页面中的起始字符位置
        source_end: 源文本在页面中的结束字符位置
        source_text: 源文本内容（匹配查询的原始文本）
        target_pdf_id: 目标PDF文档的数据库ID
        target_page: 目标文档中匹配位置的页码
        target_text: 目标文档中匹配到的文本内容
        confidence: 综合置信度分数（0.0-1.0）
        match_type: 匹配类型，表示主要贡献的策略
            - 'whoosh': Whoosh索引匹配得分最高
            - 'simhash': SimHash哈希匹配得分最高
            - 'combined': 综合匹配
        scores: 各策略的原始得分字典，如 {'whoosh': 0.8, 'simhash': 0.6}

    Example:
        >>> result = MatchResult(
        ...     source_page=1, source_start=0, source_end=50,
        ...     source_text="子曰學而時習之",
        ...     target_pdf_id=1, target_page=10,
        ...     target_text="子曰學而時習之不亦說乎",
        ...     confidence=0.95, match_type='whoosh',
        ...     scores={'whoosh': 0.95, 'simhash': 0.88}
        ... )
        >>> result.confidence
        0.95
    """
    source_page: int
    source_start: int
    source_end: int
    source_text: str
    target_pdf_id: int
    target_page: int
    target_text: str
    confidence: float
    match_type: str  # 'whoosh', 'simhash', 'combined'
    scores: Dict[str, float]

    def to_dict(self) -> Dict[str, Any]:
        """
        将匹配结果转换为字典格式

        Returns:
            包含所有属性的字典，可用于JSON序列化

        Example:
            >>> result.to_dict()
            {'source_page': 1, 'source_start': 0, ...}
        """
        return asdict(self)


class MultiStrategyMatcher:
    """多策略融合匹配器"""

    # Type hints for class attributes
    index_dir: str
    use_simhash: bool
    high_threshold: float
    medium_threshold: float
    low_threshold: float
    whoosh: WhooshIndex
    simhash: Optional[SimHashIndex]
    normalizer: Any  # Normalizer type from normalizer module
    weights: Dict[str, float]

    def __init__(
        self,
        index_dir: str,
        use_simhash: bool = True,
        whoosh_weight: float = 0.6,
        simhash_weight: float = 0.4,
        high_threshold: float = DEFAULT_HIGH_CONFIDENCE,
        medium_threshold: float = DEFAULT_MEDIUM_CONFIDENCE,
        low_threshold: float = DEFAULT_LOW_CONFIDENCE
    ) -> None:
        """
        初始化匹配器

        Args:
            index_dir: 索引目录
            use_simhash: 是否使用SimHash索引
            whoosh_weight: Whoosh权重
            simhash_weight: SimHash权重
            high_threshold: 高置信度阈值
            medium_threshold: 中置信度阈值
            low_threshold: 低置信度阈值
        """
        self.index_dir = index_dir
        self.use_simhash = use_simhash

        # 置信度阈值
        self.high_threshold = high_threshold
        self.medium_threshold = medium_threshold
        self.low_threshold = low_threshold

        # 索引
        whoosh_dir = os.path.join(index_dir, "whoosh")
        self.whoosh = WhooshIndex(whoosh_dir)

        if use_simhash:
            simhash_dir = os.path.join(index_dir, "simhash")
            self.simhash = SimHashIndex(simhash_dir)
        else:
            self.simhash = None

        # 规范化器
        self.normalizer = get_normalizer()

        # 权重
        self.weights = {
            'whoosh': whoosh_weight,
            'simhash': simhash_weight if use_simhash else 0.0,
        }

    def get_confidence_level(self, confidence: float) -> str:
        """
        根据置信度获取置信度级别

        Args:
            confidence: 置信度值

        Returns:
            置信度级别: 'high', 'medium', 'low' 或 'none'
        """
        if confidence >= self.high_threshold:
            return 'high'
        elif confidence >= self.medium_threshold:
            return 'medium'
        elif confidence >= self.low_threshold:
            return 'low'
        else:
            return 'none'

    def set_thresholds(
        self,
        high_threshold: Optional[float] = None,
        medium_threshold: Optional[float] = None,
        low_threshold: Optional[float] = None
    ) -> None:
        """
        设置置信度阈值

        Args:
            high_threshold: 高置信度阈值
            medium_threshold: 中置信度阈值
            low_threshold: 低置信度阈值
        """
        if high_threshold is not None:
            self.high_threshold = high_threshold
        if medium_threshold is not None:
            self.medium_threshold = medium_threshold
        if low_threshold is not None:
            self.low_threshold = low_threshold

    def load_indexes(self) -> None:
        """加载索引"""
        self.whoosh.open_index()
        if self.use_simhash and self.simhash:
            self.simhash.load()

    def build_indexes(
        self,
        docs: List[Dict[str, Any]],
        window_size: int = 60,
        stride: int = 30,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Dict[str, int]:
        """
        构建索引

        Args:
            docs: 文档列表，每个文档包含 pdf_id, page, text
            window_size: 滑动窗口大小
            stride: 滑动步长
            progress_callback: 进度回调

        Returns:
            索引统计
        """
        stats = {}

        if progress_callback:
            progress_callback(0, 2, "构建Whoosh索引...")

        # 构建Whoosh索引
        whoosh_count = self.whoosh.build_from_docs(docs, window_size, stride)
        stats['whoosh'] = whoosh_count

        if progress_callback:
            progress_callback(1, 2, "构建SimHash索引...")

        # 构建SimHash索引
        if self.use_simhash and self.simhash:
            simhash_count = self.simhash.build_from_docs(docs, window_size, stride)
            self.simhash.save()
            stats['simhash'] = simhash_count
        else:
            stats['simhash'] = 0

        if progress_callback:
            progress_callback(2, 2, "索引构建完成")

        return stats

    def clear_indexes(self) -> None:
        """清空索引"""
        self.whoosh.clear_index()
        if self.use_simhash and self.simhash:
            self.simhash.clear()

    def match_text(self, text: str, top_k: int = 5) -> List[MatchResult]:
        """
        对单个文本片段进行匹配

        Args:
            text: 查询文本
            top_k: 返回结果数

        Returns:
            匹配结果列表
        """
        # 只移除空白和标点，不做异体字转换（variant table有错误）
        normalized = self.normalizer.remove_punctuation(text)

        if len(normalized) < MIN_MATCH_LENGTH:
            return []

        # Whoosh查询
        whoosh_results = self.whoosh.search(normalized, top_k * 2)

        # SimHash查询
        if self.use_simhash and self.simhash:
            simhash_results = self.simhash.query(normalized, top_k * 2)
        else:
            simhash_results = []

        # 合并结果
        merged = self._merge_results(text, whoosh_results, simhash_results)

        # 按置信度排序
        merged.sort(key=lambda x: x.confidence, reverse=True)

        return merged[:top_k]

    def _merge_results(
        self,
        query_text: str,
        whoosh_results: List[Dict[str, Any]],
        simhash_results: List[Dict[str, Any]]
    ) -> List[MatchResult]:
        """合并索引结果"""
        # 按(pdf_id, page)聚合
        merged_dict = defaultdict(lambda: {
            'whoosh_score': 0,
            'simhash_score': 0,
            'content': '',
            'doc_id': '',
        })

        # Whoosh结果
        for r in whoosh_results:
            key = (r['pdf_id'], r['page'])
            # 使用sigmoid函数归一化，score=5时约为0.5，score=10时约为0.73
            import math
            normalized_score = 1 / (1 + math.exp(-0.2 * (r['score'] - 3)))
            merged_dict[key]['whoosh_score'] = max(
                merged_dict[key]['whoosh_score'],
                normalized_score
            )
            if not merged_dict[key]['content']:
                merged_dict[key]['content'] = r['content']
                merged_dict[key]['doc_id'] = r['doc_id']

        # SimHash结果
        for r in simhash_results:
            key = (r['pdf_id'], r['page'])
            merged_dict[key]['simhash_score'] = max(
                merged_dict[key]['simhash_score'],
                r['similarity']
            )
            if not merged_dict[key]['content']:
                merged_dict[key]['content'] = r['content']
                merged_dict[key]['doc_id'] = r['doc_id']

        # 计算综合置信度
        results = []
        for (pdf_id, page), data in merged_dict.items():
            scores = {
                'whoosh': data['whoosh_score'],
                'simhash': data['simhash_score'],
            }

            # 智能置信度计算：
            # 1. 如果两个索引都有结果，使用加权融合
            # 2. 如果只有一个索引有结果，使用该索引的分数（避免被0拉低）
            whoosh_score = scores['whoosh']
            simhash_score = scores['simhash']

            if whoosh_score > 0 and simhash_score > 0:
                # 两个索引都有结果，加权融合
                confidence = (
                    self.weights['whoosh'] * whoosh_score +
                    self.weights['simhash'] * simhash_score
                )
            elif whoosh_score > 0:
                # 只有Whoosh有结果，直接使用其分数
                confidence = whoosh_score
            elif simhash_score > 0:
                # 只有SimHash有结果，直接使用其分数
                confidence = simhash_score
            else:
                confidence = 0

            # 确定匹配类型
            max_score_type = max(scores, key=scores.get)

            if confidence >= self.low_threshold:
                results.append(MatchResult(
                    source_page=0,  # 后续填充
                    source_start=0,
                    source_end=0,
                    source_text=query_text,
                    target_pdf_id=pdf_id,
                    target_page=page,
                    target_text=data['content'],
                    confidence=confidence,
                    match_type=max_score_type,
                    scores=scores,
                ))

        return results

    def _has_min_overlap(self, source_text: str, target_text: str, min_len: int = 6) -> bool:
        """检查是否有最小重叠"""
        if len(source_text) < min_len or len(target_text) < min_len:
            return False

        target_ngrams = set()
        for i in range(len(target_text) - min_len + 1):
            target_ngrams.add(target_text[i:i + min_len])

        for i in range(len(source_text) - min_len + 1):
            if source_text[i:i + min_len] in target_ngrams:
                return True

        return False

    def match_source_text(
        self,
        source_text: str,
        source_page: int,
        window_size: int = 60,
        stride: int = 30,
        min_confidence: Optional[float] = None,
        min_overlap: int = 6,
        top_k_per_window: int = 3
    ) -> List[MatchResult]:
        """
        对原书单页文本进行匹配

        Args:
            source_text: 原书文本
            source_page: 原书页码
            window_size: 滑动窗口大小
            stride: 滑动步长
            min_confidence: 最小置信度
            min_overlap: 最小重叠字符数
            top_k_per_window: 每个窗口返回的结果数

        Returns:
            匹配结果列表
        """
        # 使用实例的低阈值作为默认值
        if min_confidence is None:
            min_confidence = self.low_threshold

        # 去除空白
        content = ''.join(source_text.split())

        if len(content) < MIN_MATCH_LENGTH:
            return []

        page_matches = []

        # 滑动窗口
        for i in range(0, max(1, len(content) - window_size + 1), stride):
            chunk = content[i:i + window_size]

            if len(chunk) < MIN_MATCH_LENGTH:
                continue

            # 匹配
            matches = self.match_text(chunk, top_k=top_k_per_window)

            for m in matches:
                if m.confidence >= min_confidence:
                    # 过滤重叠字数过少的匹配
                    if not self._has_min_overlap(m.source_text, m.target_text, min_overlap):
                        continue

                    m.source_page = source_page
                    m.source_start = i
                    m.source_end = i + len(chunk)
                    page_matches.append(m)

        # 去重：同一页同一目标只保留最高置信度
        if page_matches:
            unique_matches = {}
            for m in page_matches:
                key = (m.target_pdf_id, m.target_page)
                if key not in unique_matches or m.confidence > unique_matches[key].confidence:
                    unique_matches[key] = m

            return list(unique_matches.values())

        return []

    def match_source_text_parallel(
        self,
        source_text: str,
        source_page: int,
        window_size: int = 60,
        stride: int = 30,
        min_confidence: Optional[float] = None,
        min_overlap: int = 6,
        top_k_per_window: int = 3,
        max_workers: int = 4
    ) -> List[MatchResult]:
        """
        并行版本的原书文本匹配

        使用ThreadPoolExecutor并行处理多个滑动窗口，提高匹配效率。
        Whoosh和SimHash索引都是线程安全的（只读操作），可以安全地并发访问。

        Args:
            source_text: 原书文本
            source_page: 原书页码
            window_size: 滑动窗口大小
            stride: 滑动步长
            min_confidence: 最小置信度
            min_overlap: 最小重叠字符数
            top_k_per_window: 每个窗口返回的结果数
            max_workers: 最大工作线程数

        Returns:
            匹配结果列表
        """
        # 使用实例的低阈值作为默认值
        if min_confidence is None:
            min_confidence = self.low_threshold

        # 去除空白
        content = ''.join(source_text.split())

        if len(content) < MIN_MATCH_LENGTH:
            return []

        # 生成所有窗口
        windows = []
        for i in range(0, max(1, len(content) - window_size + 1), stride):
            chunk = content[i:i + window_size]
            if len(chunk) >= MIN_MATCH_LENGTH:
                windows.append((i, chunk))

        if not windows:
            return []

        # 如果窗口数量较少，使用顺序处理更高效
        if len(windows) <= 2:
            return self.match_source_text(
                source_text, source_page, window_size, stride,
                min_confidence, min_overlap, top_k_per_window
            )

        # 线程安全的结果收集
        results_lock = threading.Lock()
        page_matches = []

        def process_window(window_data):
            """处理单个窗口"""
            start_idx, chunk = window_data
            matches = self.match_text(chunk, top_k=top_k_per_window)

            local_results = []
            for m in matches:
                if m.confidence >= min_confidence:
                    # 过滤重叠字数过少的匹配
                    if not self._has_min_overlap(m.source_text, m.target_text, min_overlap):
                        continue
                    m.source_page = source_page
                    m.source_start = start_idx
                    m.source_end = start_idx + len(chunk)
                    local_results.append(m)

            return local_results

        # 并行处理所有窗口
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(process_window, w) for w in windows]

            for future in as_completed(futures):
                try:
                    results = future.result()
                    with results_lock:
                        page_matches.extend(results)
                except Exception as e:
                    # 记录错误但继续处理其他窗口
                    from .logging_config import get_logger
                    logger = get_logger("matcher")
                    logger.error(f"窗口处理失败: {e}", exc_info=True)

        # 去重：同一页同一目标只保留最高置信度
        if page_matches:
            unique_matches = {}
            for m in page_matches:
                key = (m.target_pdf_id, m.target_page)
                if key not in unique_matches or m.confidence > unique_matches[key].confidence:
                    unique_matches[key] = m
            return list(unique_matches.values())

        return []

    def get_index_stats(self) -> Dict[str, int]:
        """获取索引统计"""
        stats = {
            'whoosh': self.whoosh.get_document_count(),
        }
        if self.use_simhash and self.simhash:
            stats['simhash'] = self.simhash.get_document_count()
        else:
            stats['simhash'] = 0
        return stats

    def update_document(
        self,
        pdf_id: int,
        page: int,
        text: str,
        window_size: int = 60,
        stride: int = 30
    ) -> Dict[str, int]:
        """
        更新或添加单个文档页面的索引

        Args:
            pdf_id: 文档ID
            page: 页码
            text: 文本内容
            window_size: 滑动窗口大小
            stride: 步长

        Returns:
            各索引添加的块数统计
        """
        stats = {}

        # 更新Whoosh索引
        whoosh_count = self.whoosh.update_document(pdf_id, page, text, window_size, stride)
        stats['whoosh'] = whoosh_count

        # 更新SimHash索引
        if self.use_simhash and self.simhash:
            simhash_count = self.simhash.update_document(pdf_id, page, text, window_size, stride)
            stats['simhash'] = simhash_count
        else:
            stats['simhash'] = 0

        return stats

    def delete_document(self, pdf_id: int) -> Dict[str, int]:
        """
        从所有索引中删除指定文档

        Args:
            pdf_id: 文档ID

        Returns:
            各索引删除的块数统计
        """
        stats = {}

        # 从Whoosh索引删除
        whoosh_count = self.whoosh.delete_document(pdf_id)
        stats['whoosh'] = whoosh_count

        # 从SimHash索引删除
        if self.use_simhash and self.simhash:
            simhash_count = self.simhash.delete_document(pdf_id)
            stats['simhash'] = simhash_count
        else:
            stats['simhash'] = 0

        return stats

    def add_document_pages(
        self,
        pdf_id: int,
        pages_data: List[Dict[str, Any]],
        window_size: int = 60,
        stride: int = 30,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Dict[str, int]:
        """
        为单个文档添加多页索引

        Args:
            pdf_id: 文档ID
            pages_data: 页面数据列表，每项包含 page, text
            window_size: 滑动窗口大小
            stride: 步长
            progress_callback: 进度回调

        Returns:
            各索引添加的块数统计
        """
        stats = {'whoosh': 0, 'simhash': 0}
        total = len(pages_data)

        for i, page_data in enumerate(pages_data):
            page = page_data['page']
            text = page_data['text']

            if progress_callback:
                progress_callback(i, total, f"索引页面 {page}...")

            page_stats = self.update_document(pdf_id, page, text, window_size, stride)
            stats['whoosh'] += page_stats['whoosh']
            stats['simhash'] += page_stats['simhash']

        # 保存SimHash索引
        if self.use_simhash and self.simhash:
            self.simhash.save()

        if progress_callback:
            progress_callback(total, total, "文档索引完成")

        return stats

    def save_indexes(self) -> None:
        """保存所有索引"""
        if self.use_simhash and self.simhash:
            self.simhash.save()
