"""
依赖注入
管理各层之间的依赖关系
"""
from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.repositories.memory_repository import (
    MemoryCameraRepository,
    MemoryDetectionRepository,
    MemorySystemRepository,
    MemoryLogRepository,
    MemoryConfigRepository
)
from app.services import DetectionService, CameraService, SystemService


# 仓储层依赖
@lru_cache()
def get_camera_repository():
    """获取摄像头仓储实例"""
    return MemoryCameraRepository()


@lru_cache()
def get_detection_repository():
    """获取检测仓储实例"""
    return MemoryDetectionRepository()


@lru_cache()
def get_system_repository():
    """获取系统仓储实例"""
    return MemorySystemRepository()


@lru_cache()
def get_log_repository():
    """获取日志仓储实例"""
    return MemoryLogRepository()


@lru_cache()
def get_config_repository():
    """获取配置仓储实例"""
    return MemoryConfigRepository()


# 服务层依赖
def get_detection_service(
    detection_repo: Annotated[MemoryDetectionRepository, Depends(get_detection_repository)],
    camera_repo: Annotated[MemoryCameraRepository, Depends(get_camera_repository)]
) -> DetectionService:
    """获取检测服务实例"""
    return DetectionService(detection_repo, camera_repo)


def get_camera_service(
    camera_repo: Annotated[MemoryCameraRepository, Depends(get_camera_repository)]
) -> CameraService:
    """获取摄像头服务实例"""
    return CameraService(camera_repo)


def get_system_service(
    system_repo: Annotated[MemorySystemRepository, Depends(get_system_repository)],
    log_repo: Annotated[MemoryLogRepository, Depends(get_log_repository)]
) -> SystemService:
    """获取系统服务实例"""
    return SystemService(system_repo, log_repo)