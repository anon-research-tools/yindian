"""
进度计算工具模块
提供ETA计算和格式化功能
"""


def format_eta(elapsed_seconds: float, completed: int, total: int) -> str:
    """
    计算并格式化预计剩余时间

    Args:
        elapsed_seconds: 已用时间（秒）
        completed: 已完成数量
        total: 总数量

    Returns:
        格式化的剩余时间字符串
    """
    if completed == 0 or total == 0:
        return "计算中..."

    if completed >= total:
        return "即将完成"

    rate = completed / elapsed_seconds  # items per second
    remaining = total - completed
    eta_seconds = remaining / rate if rate > 0 else 0

    if eta_seconds < 60:
        return f"{int(eta_seconds)}秒"
    elif eta_seconds < 3600:
        minutes = int(eta_seconds // 60)
        seconds = int(eta_seconds % 60)
        return f"{minutes}分{seconds}秒"
    else:
        hours = int(eta_seconds // 3600)
        minutes = int((eta_seconds % 3600) // 60)
        return f"{hours}时{minutes}分"


def format_progress_message(doc_name: str, current: int, total: int, eta: str, extra: str = "") -> str:
    """
    格式化进度消息

    Args:
        doc_name: 文档名称
        current: 当前页码
        total: 总页数
        eta: 预计剩余时间字符串
        extra: 额外信息（如跳过原因等）

    Returns:
        格式化的进度消息
    """
    base_msg = f"[{doc_name}] 第{current}/{total}页"
    if extra:
        base_msg += f" ({extra})"
    base_msg += f" - 预计剩余: {eta}"
    return base_msg
