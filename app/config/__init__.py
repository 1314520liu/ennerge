"""
配置管理层
统一管理应用配置
"""

from .settings import Settings, get_settings

__all__ = [
    "Settings",
    "get_settings"
]