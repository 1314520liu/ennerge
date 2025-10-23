"""
内存仓储实现
用于开发和测试环境的内存数据存储
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import asyncio
from collections import defaultdict

from app.domain.entities import Camera, DetectionResult, SystemInfo, CameraStatus, SystemStatus
from app.repositories.interfaces import (
    ICameraRepository, 
    IDetectionRepository, 
    ISystemRepository, 
    ILogRepository,
    IConfigRepository
)


class MemoryCameraRepository(ICameraRepository):
    """内存摄像头仓储"""
    
    def __init__(self):
        self._cameras: Dict[str, Camera] = {}
        self._default_camera_id: Optional[str] = None
    
    async def get_by_id(self, camera_id: str) -> Optional[Camera]:
        return self._cameras.get(camera_id)
    
    async def get_all(self) -> List[Camera]:
        return list(self._cameras.values())
    
    async def save(self, camera: Camera) -> Camera:
        self._cameras[camera.id] = camera
        if self._default_camera_id is None:
            self._default_camera_id = camera.id
        return camera
    
    async def update(self, camera: Camera) -> Camera:
        if camera.id in self._cameras:
            camera.updated_at = datetime.now()
            self._cameras[camera.id] = camera
        return camera
    
    async def delete(self, camera_id: str) -> bool:
        if camera_id in self._cameras:
            del self._cameras[camera_id]
            if self._default_camera_id == camera_id:
                self._default_camera_id = next(iter(self._cameras.keys()), None)
            return True
        return False
    
    async def get_default_camera(self) -> Optional[Camera]:
        if self._default_camera_id:
            return self._cameras.get(self._default_camera_id)
        return None
    
    async def update_status(self, camera_id: str, status: str) -> bool:
        camera = self._cameras.get(camera_id)
        if camera:
            camera.status = CameraStatus(status)
            camera.updated_at = datetime.now()
            return True
        return False


class MemoryDetectionRepository(IDetectionRepository):
    """内存检测结果仓储"""
    
    def __init__(self):
        self._results: List[DetectionResult] = []
        self._results_by_camera: Dict[str, List[DetectionResult]] = defaultdict(list)
    
    async def save_result(self, result: DetectionResult) -> DetectionResult:
        self._results.append(result)
        self._results_by_camera[result.camera_id].append(result)
        
        # 保持最近1000条记录
        if len(self._results) > 1000:
            old_result = self._results.pop(0)
            camera_results = self._results_by_camera[old_result.camera_id]
            if old_result in camera_results:
                camera_results.remove(old_result)
        
        return result
    
    async def get_latest_result(self, camera_id: str) -> Optional[DetectionResult]:
        camera_results = self._results_by_camera.get(camera_id, [])
        return camera_results[-1] if camera_results else None
    
    async def get_results_by_camera(
        self, 
        camera_id: str, 
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[DetectionResult]:
        results = self._results_by_camera.get(camera_id, [])
        
        # 时间过滤
        if start_time or end_time:
            filtered_results = []
            for result in results:
                if start_time and result.timestamp < start_time:
                    continue
                if end_time and result.timestamp > end_time:
                    continue
                filtered_results.append(result)
            results = filtered_results
        
        # 按时间倒序排列并限制数量
        results.sort(key=lambda x: x.timestamp, reverse=True)
        return results[:limit]
    
    async def get_results_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime,
        camera_ids: Optional[List[str]] = None
    ) -> List[DetectionResult]:
        filtered_results = []
        
        for result in self._results:
            if result.timestamp < start_time or result.timestamp > end_time:
                continue
            if camera_ids and result.camera_id not in camera_ids:
                continue
            filtered_results.append(result)
        
        return sorted(filtered_results, key=lambda x: x.timestamp, reverse=True)
    
    async def delete_old_results(self, before_time: datetime) -> int:
        original_count = len(self._results)
        
        # 过滤结果
        self._results = [r for r in self._results if r.timestamp >= before_time]
        
        # 重建按摄像头分组的索引
        self._results_by_camera.clear()
        for result in self._results:
            self._results_by_camera[result.camera_id].append(result)
        
        return original_count - len(self._results)


class MemorySystemRepository(ISystemRepository):
    """内存系统信息仓储"""
    
    def __init__(self):
        self._system_info = SystemInfo(
            status=SystemStatus.RUNNING,
            uptime=0,
            version="1.0.0",
            start_time=datetime.now()
        )
    
    async def get_system_info(self) -> Optional[SystemInfo]:
        # 更新运行时间
        self._system_info.uptime = int((datetime.now() - self._system_info.start_time).total_seconds())
        return self._system_info
    
    async def update_system_info(self, system_info: SystemInfo) -> SystemInfo:
        self._system_info = system_info
        return system_info
    
    async def get_uptime(self) -> int:
        return int((datetime.now() - self._system_info.start_time).total_seconds())
    
    async def update_last_detection_time(self, timestamp: datetime) -> bool:
        self._system_info.last_detection_time = timestamp
        return True


class MemoryLogRepository(ILogRepository):
    """内存日志仓储"""
    
    def __init__(self):
        self._logs: List[Dict[str, Any]] = []
    
    async def get_logs(
        self,
        level: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        filtered_logs = []
        
        for log in self._logs:
            if level and log.get('level') != level:
                continue
            if start_time and log.get('timestamp', datetime.min) < start_time:
                continue
            if end_time and log.get('timestamp', datetime.max) > end_time:
                continue
            filtered_logs.append(log)
        
        # 按时间倒序排列
        filtered_logs.sort(key=lambda x: x.get('timestamp', datetime.min), reverse=True)
        
        # 分页
        return filtered_logs[offset:offset + limit]
    
    async def get_log_count(
        self,
        level: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> int:
        count = 0
        for log in self._logs:
            if level and log.get('level') != level:
                continue
            if start_time and log.get('timestamp', datetime.min) < start_time:
                continue
            if end_time and log.get('timestamp', datetime.max) > end_time:
                continue
            count += 1
        return count
    
    async def save_log(self, log_entry: Dict[str, Any]) -> bool:
        self._logs.append(log_entry)
        
        # 保持最近10000条日志
        if len(self._logs) > 10000:
            self._logs.pop(0)
        
        return True
    
    async def clear_old_logs(self, before_time: datetime) -> int:
        original_count = len(self._logs)
        self._logs = [log for log in self._logs if log.get('timestamp', datetime.max) >= before_time]
        return original_count - len(self._logs)


class MemoryConfigRepository(IConfigRepository):
    """内存配置仓储"""
    
    def __init__(self):
        self._configs: Dict[str, Any] = {}
    
    async def get_config(self, key: str) -> Optional[Any]:
        return self._configs.get(key)
    
    async def set_config(self, key: str, value: Any) -> bool:
        self._configs[key] = value
        return True
    
    async def get_all_configs(self) -> Dict[str, Any]:
        return self._configs.copy()
    
    async def delete_config(self, key: str) -> bool:
        if key in self._configs:
            del self._configs[key]
            return True
        return False