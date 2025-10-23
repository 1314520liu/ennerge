"""
API请求数据传输对象
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional


class CameraConfigRequest(BaseModel):
    """摄像头配置请求"""
    rtsp_url: str = Field(..., description="RTSP流地址")
    
    @validator('rtsp_url')
    def validate_rtsp_url(cls, v):
        if not v.startswith('rtsp://'):
            raise ValueError('RTSP URL must start with rtsp://')
        return v


class CameraInfo(BaseModel):
    """摄像头信息"""
    rtsp_url: str = Field(..., description="RTSP流地址")
    camera_id: Optional[str] = Field(None, description="摄像头ID")
    name: Optional[str] = Field(None, description="摄像头名称")
    location: Optional[str] = Field(None, description="摄像头位置")
    
    @validator('rtsp_url')
    def validate_rtsp_url(cls, v):
        if not v.startswith('rtsp://'):
            raise ValueError('RTSP URL must start with rtsp://')
        return v


class BatchDetectionOptions(BaseModel):
    """批量检测选项"""
    timeout: int = Field(10, ge=1, le=60, description="超时时间（秒）")
    parallel: bool = Field(True, description="是否并行处理")
    fail_fast: bool = Field(False, description="是否快速失败")


class BatchDetectionRequest(BaseModel):
    """批量检测请求"""
    cameras: List[CameraInfo] = Field(..., min_items=1, description="摄像头列表")
    options: Optional[BatchDetectionOptions] = Field(None, description="检测选项")
    
    @validator('cameras')
    def validate_cameras(cls, v):
        if not v:
            raise ValueError('At least one camera is required')
        return v


class LogQueryRequest(BaseModel):
    """日志查询请求"""
    level: Optional[str] = Field(None, description="日志级别")
    limit: int = Field(100, ge=1, le=1000, description="返回条数限制")
    offset: int = Field(0, ge=0, description="偏移量")
    start_time: Optional[str] = Field(None, description="开始时间")
    end_time: Optional[str] = Field(None, description="结束时间")