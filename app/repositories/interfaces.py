"""
仓储接口定义
定义数据访问的抽象接口
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.domain.entities import Camera, DetectionResult, SystemInfo


class ICameraRepository(ABC):
    """摄像头仓储接口"""
    
    @abstractmethod
    async def get_by_id(self, camera_id: str) -> Optional[Camera]:
        """根据ID获取摄像头"""
        pass
    
    @abstractmethod
    async def get_all(self) -> List[Camera]:
        """获取所有摄像头"""
        pass
    
    @abstractmethod
    async def save(self, camera: Camera) -> Camera:
        """保存摄像头"""
        pass
    
    @abstractmethod
    async def update(self, camera: Camera) -> Camera:
        """更新摄像头"""
        pass
    
    @abstractmethod
    async def delete(self, camera_id: str) -> bool:
        """删除摄像头"""
        pass
    
    @abstractmethod
    async def get_default_camera(self) -> Optional[Camera]:
        """获取默认摄像头"""
        pass
    
    @abstractmethod
    async def update_status(self, camera_id: str, status: str) -> bool:
        """更新摄像头状态"""
        pass


class IDetectionRepository(ABC):
    """检测结果仓储接口"""
    
    @abstractmethod
    async def save_result(self, result: DetectionResult) -> DetectionResult:
        """保存检测结果"""
        pass
    
    @abstractmethod
    async def get_latest_result(self, camera_id: str) -> Optional[DetectionResult]:
        """获取最新检测结果"""
        pass
    
    @abstractmethod
    async def get_results_by_camera(
        self, 
        camera_id: str, 
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[DetectionResult]:
        """根据摄像头ID获取检测结果"""
        pass
    
    @abstractmethod
    async def get_results_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime,
        camera_ids: Optional[List[str]] = None
    ) -> List[DetectionResult]:
        """根据时间范围获取检测结果"""
        pass
    
    @abstractmethod
    async def delete_old_results(self, before_time: datetime) -> int:
        """删除指定时间之前的结果"""
        pass


class ISystemRepository(ABC):
    """系统信息仓储接口"""
    
    @abstractmethod
    async def get_system_info(self) -> Optional[SystemInfo]:
        """获取系统信息"""
        pass
    
    @abstractmethod
    async def update_system_info(self, system_info: SystemInfo) -> SystemInfo:
        """更新系统信息"""
        pass
    
    @abstractmethod
    async def get_uptime(self) -> int:
        """获取系统运行时间"""
        pass
    
    @abstractmethod
    async def update_last_detection_time(self, timestamp: datetime) -> bool:
        """更新最后检测时间"""
        pass


class ILogRepository(ABC):
    """日志仓储接口"""
    
    @abstractmethod
    async def get_logs(
        self,
        level: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """获取日志"""
        pass
    
    @abstractmethod
    async def get_log_count(
        self,
        level: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> int:
        """获取日志总数"""
        pass
    
    @abstractmethod
    async def save_log(self, log_entry: Dict[str, Any]) -> bool:
        """保存日志"""
        pass
    
    @abstractmethod
    async def clear_old_logs(self, before_time: datetime) -> int:
        """清理旧日志"""
        pass


class IConfigRepository(ABC):
    """配置仓储接口"""
    
    @abstractmethod
    async def get_config(self, key: str) -> Optional[Any]:
        """获取配置值"""
        pass
    
    @abstractmethod
    async def set_config(self, key: str, value: Any) -> bool:
        """设置配置值"""
        pass
    
    @abstractmethod
    async def get_all_configs(self) -> Dict[str, Any]:
        """获取所有配置"""
        pass
    
    @abstractmethod
    async def delete_config(self, key: str) -> bool:
        """删除配置"""
        pass