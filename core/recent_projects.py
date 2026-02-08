"""
最近项目管理模块
管理和持久化最近访问的项目列表
"""
import os
import json
from typing import List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from .logging_config import get_logger

logger = get_logger("recent_projects")

# Recent projects file path
RECENT_PROJECTS_FILE = os.path.expanduser("~/.yindian_recent.json")
MAX_RECENT_PROJECTS = 10


@dataclass
class RecentProject:
    """最近项目记录"""
    name: str
    path: str
    last_accessed: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "RecentProject":
        return cls(**d)


class RecentProjectsManager:
    """最近项目管理器"""

    def __init__(self, file_path: str = None, max_projects: int = MAX_RECENT_PROJECTS):
        self.file_path = file_path or RECENT_PROJECTS_FILE
        self.max_projects = max_projects
        self._projects: List[RecentProject] = []
        self._load()

    def _load(self):
        """加载最近项目列表"""
        if not os.path.exists(self.file_path):
            self._projects = []
            return

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._projects = [RecentProject.from_dict(p) for p in data.get("projects", [])]
        except Exception as e:
            logger.warning(f"加载最近项目失败: {e}")
            self._projects = []

    def _save(self):
        """保存最近项目列表"""
        try:
            data = {
                "version": 1,
                "projects": [p.to_dict() for p in self._projects]
            }
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存最近项目失败: {e}")

    def add_project(self, name: str, path: str):
        """添加或更新项目到最近列表"""
        # Remove if exists
        self._projects = [p for p in self._projects if p.path != path]

        # Add to front
        project = RecentProject(
            name=name,
            path=path,
            last_accessed=datetime.now().isoformat()
        )
        self._projects.insert(0, project)

        # Trim to max
        self._projects = self._projects[:self.max_projects]

        self._save()

    def remove_project(self, path: str):
        """从列表移除项目"""
        self._projects = [p for p in self._projects if p.path != path]
        self._save()

    def get_recent_projects(self) -> List[RecentProject]:
        """获取最近项目列表"""
        # Filter out non-existent paths
        valid = []
        changed = False
        for p in self._projects:
            if os.path.exists(p.path):
                valid.append(p)
            else:
                changed = True

        if changed:
            self._projects = valid
            self._save()

        return self._projects

    def clear(self):
        """清空最近项目列表"""
        self._projects = []
        self._save()


# Global instance
_manager: Optional[RecentProjectsManager] = None

def get_recent_projects_manager() -> RecentProjectsManager:
    """获取全局最近项目管理器"""
    global _manager
    if _manager is None:
        _manager = RecentProjectsManager()
    return _manager
