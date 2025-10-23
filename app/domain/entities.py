"""
领域实体定义
包含系统的核心业务实体
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from enum import Enum


class CameraStatus(Enum):
    """摄像头状态枚举"""
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"
    CONNECTING = "connecting"


class SystemStatus(Enum):
    """系统状态枚举"""
    RUNNING = "running"
    STOPPED = "stopped"
    ERROR = "error"
    STARTING = "starting"


@dataclass
class Camera:
    """摄像头实体"""
    id: str
    name: str
    rtsp_url: str
    location: Optional[str] = None
    status: CameraStatus = CameraStatus.DISCONNECTED
    last_connected_at: Optional[datetime] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def connect(self) -> None:
        """连接摄像头"""
        self.status = CameraStatus.CONNECTING
        self.updated_at = datetime.now()
    
    def mark_connected(self) -> None:
        """标记为已连接"""
        self.status = CameraStatus.CONNECTED
        self.last_connected_at = datetime.now()
        self.updated_at = datetime.now()
    
    def mark_disconnected(self) -> None:
        """标记为已断开"""
        self.status = CameraStatus.DISCONNECTED
        self.updated_at = datetime.now()
    
    def mark_error(self) -> None:
        """标记为错误状态"""
        self.status = CameraStatus.ERROR
        self.updated_at = datetime.now()


@dataclass
class DetectionResult:
    """检测结果实体"""
    camera_id: str
    has_person: bool
    person_count: int
    confidence: float
    timestamp: datetime
    bounding_boxes: Optional[List[dict]] = None
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    @property
    def status(self) -> int:
        """返回状态码，兼容旧API"""
        return 1 if self.has_person else 0


@dataclass
class SystemInfo:
    """系统信息实体"""
    status: SystemStatus
    uptime: int  # 运行时间（秒）
    version: str
    start_time: datetime
    last_detection_time: Optional[datetime] = None
    
    def update_last_detection(self) -> None:
        """更新最后检测时间"""
        self.last_detection_time = datetime.now()


@dataclass
class BatchDetectionRequest:
    """批量检测请求实体"""
    cameras: List[Camera]
    timeout: int = 10
    parallel: bool = True
    fail_fast: bool = False
    
    def validate(self) -> bool:
        """验证请求参数"""
        if not self.cameras:
            return False
        if self.timeout <= 0:
            return False
        return True


@dataclass
class BatchDetectionResult:
    """批量检测结果实体"""
    results: List[DetectionResult]
    total_cameras: int
    successful_detections: int
    failed_detections: int
    execution_time: float
    timestamp: datetime
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    @property
    def success_rate(self) -> float:
        """成功率"""
        if self.total_cameras == 0:
            return 0.0
        return self.successful_detections / self.total_cameras