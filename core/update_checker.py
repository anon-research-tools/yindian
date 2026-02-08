"""
更新检查模块
通过 GitHub Releases API 检查新版本
"""
import json
import os
from typing import Optional, Callable
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from threading import Thread

from .logging_config import get_logger
from .version import __version__, compare_versions

logger = get_logger("update_checker")

# GitHub repository info - 可通过环境变量配置
# 如果未配置，更新检查将被禁用
GITHUB_OWNER = os.environ.get("YINDIAN_GITHUB_OWNER", "")
GITHUB_REPO = os.environ.get("YINDIAN_GITHUB_REPO", "")

def _get_releases_api_url() -> str:
    """获取 GitHub Releases API URL"""
    if not GITHUB_OWNER or not GITHUB_REPO:
        return ""
    return f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"


class UpdateInfo:
    """更新信息"""

    def __init__(
        self,
        available: bool,
        current_version: str,
        latest_version: str = None,
        release_url: str = None,
        release_notes: str = None,
        published_at: str = None,
        download_url: str = None
    ):
        """
        初始化更新信息

        Args:
            available: 是否有可用更新
            current_version: 当前版本号
            latest_version: 最新版本号
            release_url: 发布页面URL
            release_notes: 更新说明
            published_at: 发布时间
            download_url: 下载链接
        """
        self.available = available
        self.current_version = current_version
        self.latest_version = latest_version
        self.release_url = release_url
        self.release_notes = release_notes
        self.published_at = published_at
        self.download_url = download_url

    def __repr__(self) -> str:
        return (
            f"UpdateInfo(available={self.available}, "
            f"current='{self.current_version}', "
            f"latest='{self.latest_version}')"
        )


def check_for_updates(timeout: int = 5) -> Optional[UpdateInfo]:
    """
    检查是否有可用更新

    通过 GitHub Releases API 获取最新版本信息并与当前版本比较。

    Args:
        timeout: 请求超时时间（秒）

    Returns:
        UpdateInfo 对象，如果检查失败返回 None
    """
    # 检查是否配置了 GitHub 仓库信息
    releases_url = _get_releases_api_url()
    if not releases_url:
        logger.debug("更新检查未配置（YINDIAN_GITHUB_OWNER 和 YINDIAN_GITHUB_REPO 环境变量未设置），跳过")
        return None

    try:
        logger.debug(f"正在检查更新: {releases_url}")

        request = Request(
            releases_url,
            headers={
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "Yindian-App"
            }
        )

        with urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode('utf-8'))

        latest_version = data.get("tag_name", "").lstrip("v")

        if not latest_version:
            logger.debug("无法获取最新版本号")
            return None

        # Compare versions
        has_update = compare_versions(latest_version, __version__) > 0

        # Extract download URL for macOS/Windows if available
        download_url = None
        assets = data.get("assets", [])
        for asset in assets:
            name = asset.get("name", "").lower()
            if "mac" in name or "darwin" in name or "dmg" in name:
                download_url = asset.get("browser_download_url")
                break
            elif "win" in name or "exe" in name:
                download_url = asset.get("browser_download_url")
                break

        update_info = UpdateInfo(
            available=has_update,
            current_version=__version__,
            latest_version=latest_version,
            release_url=data.get("html_url"),
            release_notes=data.get("body", ""),
            published_at=data.get("published_at"),
            download_url=download_url
        )

        logger.debug(f"更新检查完成: {update_info}")
        return update_info

    except (URLError, HTTPError) as e:
        logger.debug(f"更新检查网络错误: {e}")
        return None
    except json.JSONDecodeError as e:
        logger.debug(f"更新检查JSON解析错误: {e}")
        return None
    except Exception as e:
        logger.warning(f"更新检查出错: {e}")
        return None


def check_for_updates_async(callback: Callable[[Optional[UpdateInfo]], None]) -> Thread:
    """
    异步检查更新

    在后台线程中检查更新，完成后调用回调函数。

    Args:
        callback: 回调函数，接收 UpdateInfo 或 None

    Returns:
        Thread 对象

    Example:
        def on_update_checked(info):
            if info and info.available:
                print(f"发现新版本: {info.latest_version}")

        check_for_updates_async(on_update_checked)
    """
    def _check():
        try:
            result = check_for_updates()
            callback(result)
        except Exception as e:
            logger.error(f"异步更新检查出错: {e}")
            callback(None)

    thread = Thread(target=_check, daemon=True, name="UpdateChecker")
    thread.start()
    return thread


def get_github_releases_url() -> str:
    """
    获取 GitHub Releases 页面 URL

    Returns:
        GitHub Releases 页面 URL，如果未配置返回空字符串
    """
    if not GITHUB_OWNER or not GITHUB_REPO:
        return ""
    return f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/releases"
