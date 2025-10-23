"""
API响应数据传输对象
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime


class BaseResponse(BaseModel):
    """基础响应"""
    success: bool = Field(..., description="操作是否成功")
    message: Optional[str] = Field(None, description="响应消息")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间")


class DetectionResponse(BaseResponse):
    """检测响应"""
    status: int = Field(..., description="检测状态：0表示无人，1表示有人")
    confidence: float = Field(..., description="置信度")
    timestamp: str = Field(..., description="检测时间")
    camera_id: Optional[str] = Field(None, description="摄像头ID")


class CameraDetectionResult(BaseModel):
    """单个摄像头检测结果"""
    camera_id: str = Field(..., description="摄像头ID")
    camera_name: Optional[str] = Field(None, description="摄像头名称")
    success: bool = Field(..., description="检测是否成功")
    detection: Optional[DetectionResponse] = Field(None, description="检测结果")
    error: Optional[str] = Field(None, description="错误信息")
    execution_time: float = Field(..., description="执行时间（秒）")


class BatchDetectionResponse(BaseModel):
    """批量检测响应"""
    success: bool = Field(..., description="整体是否成功")
    total_cameras: int = Field(..., description="总摄像头数")
    successful_detections: int = Field(..., description="成功检测数")
    failed_detections: int = Field(..., description="失败检测数")
    results: List[CameraDetectionResult] = Field(..., description="检测结果列表")
    execution_time: float = Field(..., description="总执行时间（秒）")
    timestamp: datetime = Field(..., description="响应时间")
    
    @property
    def success_rate(self) -> float:
        """成功率"""
        if self.total_cameras == 0:
            return 0.0
        return self.successful_detections / self.total_cameras


class CameraStatusResponse(BaseModel):
    """摄像头状态响应"""
    camera_id: str = Field(..., description="摄像头ID")
    status: str = Field(..., description="连接状态")
    rtsp_url: str = Field(..., description="RTSP地址")
    last_connected_at: Optional[datetime] = Field(None, description="最后连接时间")


class SystemStatusResponse(BaseModel):
    """系统状态响应"""
    status: str = Field(..., description="系统状态")
    uptime: int = Field(..., description="运行时间（秒）")
    version: str = Field(..., description="系统版本")
    camera_status: str = Field(..., description="摄像头状态")
    last_detection_time: Optional[datetime] = Field(None, description="最后检测时间")
    memory_usage: Optional[dict] = Field(None, description="内存使用情况")
    cpu_usage: Optional[float] = Field(None, description="CPU使用率")


class LogEntry(BaseModel):
    """日志条目"""
    timestamp: datetime = Field(..., description="时间戳")
    level: str = Field(..., description="日志级别")
    message: str = Field(..., description="日志消息")
    module: Optional[str] = Field(None, description="模块名")


class LogResponse(BaseModel):
    """日志响应"""
    logs: List[LogEntry] = Field(..., description="日志列表")
    total: int = Field(..., description="总日志数")
    page: int = Field(..., description="当前页")
    page_size: int = Field(..., description="页大小")


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = Field(False, description="操作是否成功")
    error_code: str = Field(..., description="错误代码")
    error_message: str = Field(..., description="错误消息")
    details: Optional[dict] = Field(None, description="错误详情")
    timestamp: datetime = Field(default_factory=datetime.now, description="错误时间")


class HealthCheckResponse(BaseModel):
    """健康检查响应"""
    status: str = Field(..., description="健康状态")
    checks: dict = Field(..., description="各组件检查结果")
    timestamp: datetime = Field(default_factory=datetime.now, description="检查时间")
    uptime: int = Field(..., description="运行时间（秒）")