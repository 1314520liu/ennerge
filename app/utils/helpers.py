import os
import time
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# 获取日志记录器
logger = logging.getLogger(__name__)

def get_timestamp() -> str:
    """
    获取当前时间戳（ISO格式）
    
    Returns:
        str: ISO格式的时间戳
    """
    return datetime.now().isoformat()

def format_duration(seconds: int) -> str:
    """
    将秒数格式化为可读的持续时间字符串
    
    Args:
        seconds: 持续时间（秒）
        
    Returns:
        str: 格式化的持续时间字符串（例如：2小时45分钟30秒）
    """
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    
    parts = []
    if days > 0:
        parts.append(f"{days}天")
    if hours > 0:
        parts.append(f"{hours}小时")
    if minutes > 0:
        parts.append(f"{minutes}分钟")
    if seconds > 0 or not parts:
        parts.append(f"{seconds}秒")
    
    return "，".join(parts)

def safe_get_env(key: str, default: Any = None) -> Any:
    """
    安全地获取环境变量，如果不存在则返回默认值
    
    Args:
        key: 环境变量名
        default: 默认值
        
    Returns:
        Any: 环境变量值或默认值
    """
    return os.getenv(key, default)

def measure_execution_time(func):
    """
    测量函数执行时间的装饰器
    
    Args:
        func: 要测量的函数
        
    Returns:
        函数的包装器
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.debug(f"函数 {func.__name__} 执行时间: {execution_time:.4f}秒")
        return result
    return wrapper