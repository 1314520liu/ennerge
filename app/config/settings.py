"""
应用配置设置
统一管理所有配置项
"""
import os
from functools import lru_cache
from typing import Optional, List
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用基本配置
    app_name: str = Field(default="Classroom Human Body Detection System", description="应用名称")
    app_version: str = Field(default="1.0.0", description="应用版本")
    debug: bool = Field(default=False, description="调试模式")
    
    # API配置
    api_host: str = Field(default="0.0.0.0", description="API主机地址")
    api_port: int = Field(default=8000, description="API端口")
    api_key: Optional[str] = Field(default=None, description="API密钥")
    
    # 检测模型配置
    model_path: str = Field(default="models/yolo11n.pt", description="YOLO模型路径")
    model_device: str = Field(default="cpu", description="模型运行设备")
    confidence_threshold: float = Field(default=0.5, description="置信度阈值")
    
    # 摄像头配置
    default_rtsp_url: Optional[str] = Field(default=None, description="默认RTSP地址")
    camera_timeout: int = Field(default=10, description="摄像头连接超时时间(秒)")
    frame_width: int = Field(default=640, description="帧宽度")
    frame_height: int = Field(default=480, description="帧高度")
    
    # GStreamer配置
    use_gstreamer: bool = Field(default=False, description="是否使用GStreamer")
    gstreamer_backend: str = Field(default="nvdec", description="GStreamer后端")
    
    # 日志配置
    log_level: str = Field(default="INFO", description="日志级别")
    log_file: str = Field(default="logs/app.log", description="日志文件路径")
    log_max_size: int = Field(default=10485760, description="日志文件最大大小(字节)")
    log_backup_count: int = Field(default=5, description="日志备份文件数量")
    
    # 数据库配置（预留）
    database_url: Optional[str] = Field(default=None, description="数据库连接URL")
    
    # Redis配置（预留）
    redis_url: Optional[str] = Field(default=None, description="Redis连接URL")
    
    # 系统监控配置
    system_metrics_interval: int = Field(default=60, description="系统指标收集间隔(秒)")
    log_retention_days: int = Field(default=30, description="日志保留天数")
    
    # 批量检测配置
    max_batch_cameras: int = Field(default=20, description="批量检测最大摄像头数量")
    batch_detection_timeout: int = Field(default=30, description="批量检测超时时间(秒)")
    
    # 安全配置
    allowed_hosts: List[str] = Field(default=["*"], description="允许的主机列表")
    cors_origins: List[str] = Field(default=["*"], description="CORS允许的源")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        
        # 环境变量前缀
        env_prefix = "APP_"
        
        # 字段别名，支持多种环境变量名
        fields = {
            "api_key": {"env": ["APP_API_KEY", "API_KEY"]},
            "default_rtsp_url": {"env": ["APP_DEFAULT_RTSP_URL", "DEFAULT_RTSP_URL", "RTSP_URL"]},
            "model_path": {"env": ["APP_MODEL_PATH", "MODEL_PATH"]},
            "model_device": {"env": ["APP_MODEL_DEVICE", "MODEL_DEVICE"]},
            "use_gstreamer": {"env": ["APP_USE_GSTREAMER", "USE_GSTREAMER"]},
            "gstreamer_backend": {"env": ["APP_GSTREAMER_BACKEND", "GSTREAMER_BACKEND"]},
            "database_url": {"env": ["APP_DATABASE_URL", "DATABASE_URL"]},
            "redis_url": {"env": ["APP_REDIS_URL", "REDIS_URL"]},
        }
    
    def get_model_config(self) -> dict:
        """获取模型配置"""
        return {
            "model_path": self.model_path,
            "device": self.model_device,
            "confidence_threshold": self.confidence_threshold
        }
    
    def get_camera_config(self) -> dict:
        """获取摄像头配置"""
        return {
            "default_rtsp_url": self.default_rtsp_url,
            "timeout": self.camera_timeout,
            "frame_width": self.frame_width,
            "frame_height": self.frame_height,
            "use_gstreamer": self.use_gstreamer,
            "gstreamer_backend": self.gstreamer_backend
        }
    
    def get_logging_config(self) -> dict:
        """获取日志配置"""
        return {
            "level": self.log_level,
            "file": self.log_file,
            "max_size": self.log_max_size,
            "backup_count": self.log_backup_count
        }
    
    def get_api_config(self) -> dict:
        """获取API配置"""
        return {
            "host": self.api_host,
            "port": self.api_port,
            "api_key": self.api_key,
            "allowed_hosts": self.allowed_hosts,
            "cors_origins": self.cors_origins
        }
    
    def is_production(self) -> bool:
        """判断是否为生产环境"""
        return not self.debug
    
    def validate_config(self) -> List[str]:
        """验证配置有效性，返回错误信息列表"""
        errors = []
        
        # 检查模型文件是否存在
        if not os.path.exists(self.model_path):
            errors.append(f"模型文件不存在: {self.model_path}")
        
        # 检查日志目录
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            try:
                os.makedirs(log_dir, exist_ok=True)
            except Exception as e:
                errors.append(f"无法创建日志目录 {log_dir}: {str(e)}")
        
        # 检查端口范围
        if not (1 <= self.api_port <= 65535):
            errors.append(f"API端口超出有效范围: {self.api_port}")
        
        # 检查置信度阈值
        if not (0.0 <= self.confidence_threshold <= 1.0):
            errors.append(f"置信度阈值超出有效范围: {self.confidence_threshold}")
        
        return errors


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（单例模式）"""
    return Settings()


# 全局配置实例
settings = get_settings()