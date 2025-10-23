"""
API控制器层
负责HTTP请求处理和响应格式化
"""

from .detection_controller import detection_router
from .camera_controller import camera_router
from .system_controller import system_router
from .logs_controller import logs_router

__all__ = [
    "detection_router",
    "camera_router", 
    "system_router",
    "logs_router"
]