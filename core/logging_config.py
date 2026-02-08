"""
结构化日志配置模块
提供统一的日志配置和格式化
"""
import os
import logging
import logging.handlers
from datetime import datetime
from typing import Optional

# Default log directory
DEFAULT_LOG_DIR = os.path.expanduser("~/.yindian/logs")

def setup_logging(
    log_dir: str = None,
    level: int = logging.INFO,
    console_output: bool = True,
    file_output: bool = True,
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    配置日志系统

    Args:
        log_dir: 日志目录，默认 ~/.yindian/logs
        level: 日志级别
        console_output: 是否输出到控制台
        file_output: 是否输出到文件
        max_bytes: 单个日志文件最大字节数
        backup_count: 保留的日志文件数量

    Returns:
        根日志记录器
    """
    # Create log directory
    log_dir = log_dir or DEFAULT_LOG_DIR
    os.makedirs(log_dir, exist_ok=True)

    # Get root logger for the package
    logger = logging.getLogger("yindian")
    logger.setLevel(level)

    # Clear existing handlers
    logger.handlers.clear()

    # Formatter with Chinese-friendly format
    formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    if console_output:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler with rotation
    if file_output:
        log_file = os.path.join(log_dir, f"yindian_{datetime.now().strftime('%Y%m%d')}.log")
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的日志记录器

    Args:
        name: 日志记录器名称（通常是模块名）

    Returns:
        日志记录器
    """
    return logging.getLogger(f"yindian.{name}")


# Initialize default logging on import
_root_logger: Optional[logging.Logger] = None

def init_default_logging():
    """初始化默认日志配置"""
    global _root_logger
    if _root_logger is None:
        _root_logger = setup_logging()
    return _root_logger
