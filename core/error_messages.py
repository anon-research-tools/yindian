"""
中文错误消息模块
将技术性错误翻译为用户友好的中文提示
"""
from typing import Dict, Optional

# Error message mapping: English pattern -> Chinese translation
ERROR_MESSAGES: Dict[str, str] = {
    # File errors
    "FileNotFoundError": "找不到指定的文件",
    "file not found": "找不到指定的文件",
    "No such file": "文件不存在",
    "Permission denied": "没有访问权限，请检查文件权限",
    "PermissionError": "没有访问权限，请检查文件权限",
    "IsADirectoryError": "指定的路径是目录，不是文件",
    "NotADirectoryError": "指定的路径不是目录",

    # PDF errors
    "not a valid PDF": "不是有效的PDF文件",
    "cannot open PDF": "无法打开PDF文件",
    "PDF damaged": "PDF文件已损坏",
    "encrypted PDF": "PDF文件已加密，请先解密",
    "password required": "PDF文件需要密码",
    "cannot decrypt": "无法解密PDF文件",
    "fitz": "PDF处理出错",
    "PyMuPDF": "PDF处理出错",

    # OCR errors
    "OCR failed": "文字识别失败",
    "No text detected": "未检测到文字",
    "image too small": "图片太小，无法识别",
    "unsupported format": "不支持的图片格式",
    "PaddleOCR": "PaddleOCR识别出错",
    "paddle": "PaddleOCR识别出错",
    "Gemini": "Gemini API调用出错",

    # API errors
    "API key": "API密钥无效或已过期",
    "api_key": "API密钥无效或已过期",
    "Invalid API": "API密钥无效",
    "rate limit": "API请求过于频繁，请稍后再试",
    "quota exceeded": "API配额已用尽",
    "RESOURCE_EXHAUSTED": "API配额已用尽",
    "network error": "网络连接失败，请检查网络",
    "connection refused": "无法连接到服务器",
    "ConnectionRefusedError": "无法连接到服务器",
    "timeout": "连接超时，请检查网络",
    "TimeoutError": "连接超时，请检查网络",
    "ConnectionError": "网络连接错误",
    "SSLError": "SSL安全连接失败",

    # Memory errors
    "MemoryError": "内存不足，请尝试处理较小的文件",
    "out of memory": "内存不足，请尝试处理较小的文件",
    "ResourceExhausted": "系统资源不足",

    # Index errors
    "index corrupted": "索引已损坏，请重新构建",
    "whoosh": "全文索引错误",
    "simhash": "相似度索引错误",
    "IndexError": "索引越界错误",
    "EmptyIndexError": "索引为空",

    # Database errors
    "sqlite": "数据库操作出错",
    "database is locked": "数据库被锁定，请稍后重试",
    "no such table": "数据库表不存在",
    "IntegrityError": "数据完整性错误",

    # General errors
    "unexpected error": "发生未知错误",
    "ValueError": "参数值无效",
    "TypeError": "参数类型错误",
    "AttributeError": "属性访问错误",
    "KeyError": "键值不存在",
    "RuntimeError": "运行时错误",
    "OSError": "操作系统错误",
    "IOError": "输入输出错误",
}


def translate_error(error: Exception) -> str:
    """
    将异常翻译为中文消息

    Args:
        error: 异常对象

    Returns:
        中文错误消息
    """
    error_str = str(error).lower()
    error_type = type(error).__name__

    # First check error type
    if error_type in ERROR_MESSAGES:
        base_message = ERROR_MESSAGES[error_type]
        # Include some context from original error if it adds value
        original = str(error).strip()
        if original and len(original) < 100:
            return f"{base_message}: {original}"
        return base_message

    # Then check error message patterns
    for pattern, message in ERROR_MESSAGES.items():
        if pattern.lower() in error_str:
            return message

    # Default message with original error
    return f"处理出错: {str(error)}"


def get_error_message(error_key: str) -> str:
    """
    根据错误键获取中文消息

    Args:
        error_key: 错误键

    Returns:
        中文错误消息
    """
    return ERROR_MESSAGES.get(error_key, f"未知错误: {error_key}")


def get_error_suggestion(error: Exception) -> Optional[str]:
    """
    根据错误类型提供解决建议

    Args:
        error: 异常对象

    Returns:
        解决建议，如果没有建议则返回None
    """
    error_str = str(error).lower()
    error_type = type(error).__name__

    suggestions = {
        "FileNotFoundError": "请检查文件路径是否正确，文件是否已被移动或删除。",
        "PermissionError": "请检查文件权限，或尝试以管理员身份运行程序。",
        "API key": "请在设置中检查API密钥是否正确配置。",
        "rate limit": "请等待几分钟后再试，或考虑升级API配额。",
        "quota exceeded": "请检查API使用量，或升级您的API计划。",
        "timeout": "请检查网络连接，或稍后重试。",
        "MemoryError": "请关闭其他程序释放内存，或分批处理文件。",
        "encrypted PDF": "请使用PDF阅读器解除文件加密后再试。",
        "database is locked": "请关闭其他正在使用该项目的程序。",
    }

    # Check error type
    if error_type in suggestions:
        return suggestions[error_type]

    # Check error message patterns
    for pattern, suggestion in suggestions.items():
        if pattern.lower() in error_str:
            return suggestion

    return None


class YindianError(Exception):
    """引典软件自定义异常基类"""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        self.message = message
        self.original_error = original_error
        super().__init__(message)

    def __str__(self):
        return self.message

    def get_details(self) -> str:
        """获取详细错误信息"""
        if self.original_error:
            return f"{self.message}\n\n技术详情: {str(self.original_error)}"
        return self.message


class PDFError(YindianError):
    """PDF处理错误"""
    pass


class OCRError(YindianError):
    """OCR识别错误"""
    pass


class IndexBuildError(YindianError):
    """索引构建错误"""
    pass


class MatchError(YindianError):
    """匹配处理错误"""
    pass


class ConfigError(YindianError):
    """配置错误"""
    pass


class NetworkError(YindianError):
    """网络错误"""
    pass
