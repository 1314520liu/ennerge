"""
值对象定义
包含不可变的值对象
"""
from dataclasses import dataclass
from typing import Optional
import re


@dataclass(frozen=True)
class RTSPUrl:
    """RTSP URL值对象"""
    url: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid RTSP URL: {self.url}")
    
    def is_valid(self) -> bool:
        """验证RTSP URL格式"""
        if not self.url:
            return False
        
        # 基本的RTSP URL格式验证
        rtsp_pattern = r'^rtsp://[^\s/$.?#].[^\s]*$'
        return bool(re.match(rtsp_pattern, self.url, re.IGNORECASE))
    
    @property
    def host(self) -> Optional[str]:
        """提取主机地址"""
        try:
            # rtsp://host:port/path -> host
            parts = self.url.replace('rtsp://', '').split('/')
            if parts:
                host_port = parts[0].split(':')
                return host_port[0]
        except:
            pass
        return None
    
    @property
    def port(self) -> Optional[int]:
        """提取端口号"""
        try:
            parts = self.url.replace('rtsp://', '').split('/')
            if parts:
                host_port = parts[0].split(':')
                if len(host_port) > 1:
                    return int(host_port[1])
        except:
            pass
        return None


@dataclass(frozen=True)
class Confidence:
    """置信度值对象"""
    value: float
    
    def __post_init__(self):
        if not (0.0 <= self.value <= 1.0):
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got: {self.value}")
    
    def is_high(self, threshold: float = 0.8) -> bool:
        """判断是否为高置信度"""
        return self.value >= threshold
    
    def is_low(self, threshold: float = 0.3) -> bool:
        """判断是否为低置信度"""
        return self.value <= threshold


@dataclass(frozen=True)
class BoundingBox:
    """边界框值对象"""
    x: float
    y: float
    width: float
    height: float
    
    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Width and height must be positive")
        if self.x < 0 or self.y < 0:
            raise ValueError("Coordinates must be non-negative")
    
    @property
    def area(self) -> float:
        """计算面积"""
        return self.width * self.height
    
    @property
    def center_x(self) -> float:
        """中心点X坐标"""
        return self.x + self.width / 2
    
    @property
    def center_y(self) -> float:
        """中心点Y坐标"""
        return self.y + self.height / 2
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height
        }


@dataclass(frozen=True)
class ApiKey:
    """API密钥值对象"""
    key: str
    
    def __post_init__(self):
        if not self.key or len(self.key.strip()) == 0:
            raise ValueError("API key cannot be empty")
        if len(self.key) < 8:
            raise ValueError("API key must be at least 8 characters long")
    
    def is_valid(self, expected_key: str) -> bool:
        """验证API密钥"""
        return self.key == expected_key
    
    def __str__(self) -> str:
        """隐藏部分密钥内容"""
        if len(self.key) <= 8:
            return "*" * len(self.key)
        return self.key[:4] + "*" * (len(self.key) - 8) + self.key[-4:]