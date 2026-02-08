"""
版本管理模块
"""

# Current version
__version__ = "2.0.0"
VERSION = __version__

# Version info tuple
VERSION_INFO = (2, 0, 0)


def get_version() -> str:
    """获取当前版本号"""
    return __version__


def get_version_tuple() -> tuple:
    """获取版本号元组 (major, minor, patch)"""
    return VERSION_INFO


def compare_versions(v1: str, v2: str) -> int:
    """
    比较两个版本号

    Args:
        v1: 第一个版本号
        v2: 第二个版本号

    Returns:
        -1 如果 v1 < v2
        0 如果 v1 == v2
        1 如果 v1 > v2
    """
    def parse_version(v):
        # Remove 'v' prefix if present and split by '.'
        parts = v.lstrip('v').split('.')
        # Handle versions with additional suffixes like "2.0.0-beta"
        result = []
        for part in parts:
            # Extract numeric part
            num_str = ""
            for char in part:
                if char.isdigit():
                    num_str += char
                else:
                    break
            result.append(int(num_str) if num_str else 0)
        # Pad to at least 3 components
        while len(result) < 3:
            result.append(0)
        return tuple(result[:3])

    t1 = parse_version(v1)
    t2 = parse_version(v2)

    if t1 < t2:
        return -1
    elif t1 > t2:
        return 1
    return 0
