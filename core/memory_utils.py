"""
内存监控工具模块
用于监控和管理内存使用
"""
import os
import gc
from typing import Optional, Callable
from .logging_config import get_logger

logger = get_logger("memory_utils")

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    logger.warning("psutil 未安装，内存监控功能受限")


def get_memory_usage_mb() -> float:
    """
    获取当前进程内存使用量（MB）

    Returns:
        内存使用量（MB），如果 psutil 不可用返回 -1
    """
    if not PSUTIL_AVAILABLE:
        return -1

    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)


def get_available_memory_mb() -> float:
    """
    获取系统可用内存（MB）

    Returns:
        可用内存（MB），如果 psutil 不可用返回 -1
    """
    if not PSUTIL_AVAILABLE:
        return -1

    return psutil.virtual_memory().available / (1024 * 1024)


def check_memory_pressure(threshold_mb: float = 500) -> bool:
    """
    检查是否存在内存压力

    Args:
        threshold_mb: 可用内存阈值（MB）

    Returns:
        True 表示内存紧张
    """
    available = get_available_memory_mb()
    if available < 0:
        return False
    return available < threshold_mb


def force_gc():
    """强制垃圾回收"""
    gc.collect()


def log_memory_status(context: str = ""):
    """记录当前内存状态"""
    used = get_memory_usage_mb()
    available = get_available_memory_mb()
    if used >= 0 and available >= 0:
        logger.debug(f"[{context}] 内存使用: {used:.1f}MB, 可用: {available:.1f}MB")


class MemoryManager:
    """内存管理器，用于大文件处理时的内存控制"""

    def __init__(
        self,
        low_memory_threshold_mb: float = 500,
        chunk_size: int = 50
    ):
        """
        Args:
            low_memory_threshold_mb: 低内存阈值（MB）
            chunk_size: 默认分块大小
        """
        self.low_memory_threshold = low_memory_threshold_mb
        self.chunk_size = chunk_size
        self._gc_interval = 10  # 每处理10项执行一次GC
        self._processed_count = 0

    def should_gc(self) -> bool:
        """判断是否应该执行垃圾回收"""
        self._processed_count += 1
        if self._processed_count >= self._gc_interval:
            self._processed_count = 0
            return True
        return check_memory_pressure(self.low_memory_threshold)

    def maybe_gc(self):
        """如果需要则执行垃圾回收"""
        if self.should_gc():
            force_gc()
            log_memory_status("GC后")

    def get_optimal_chunk_size(self, total_items: int, item_size_mb: float = 2.0) -> int:
        """
        根据可用内存计算最优分块大小

        Args:
            total_items: 总项目数
            item_size_mb: 每项预估内存占用（MB）

        Returns:
            建议的分块大小
        """
        available = get_available_memory_mb()
        if available < 0:
            return self.chunk_size

        # 保留 1GB 作为缓冲
        usable = max(available - 1024, 500)
        optimal = int(usable / item_size_mb)

        # 限制在合理范围内
        optimal = max(10, min(optimal, 100, total_items))
        return optimal
