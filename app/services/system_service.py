"""
系统服务
封装系统状态和日志管理相关的业务逻辑
"""
import logging
import psutil
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from app.domain.entities import SystemInfo, SystemStatus
from app.repositories.interfaces import ISystemRepository, ILogRepository
from app.dto.requests import LogQueryRequest

logger = logging.getLogger(__name__)


class SystemService:
    """系统服务类"""
    
    def __init__(self, system_repo: ISystemRepository, log_repo: ILogRepository):
        self.system_repo = system_repo
        self.log_repo = log_repo
    
    async def get_system_status(self) -> Dict[str, Any]:
        """
        获取系统状态信息
        
        Returns:
            Dict: 系统状态信息
        """
        try:
            # 获取系统信息
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # 创建系统信息实体
            system_info = SystemInfo(
                cpu_usage=cpu_percent,
                memory_usage=memory.percent,
                memory_total=memory.total,
                memory_available=memory.available,
                disk_usage=disk.percent,
                disk_total=disk.total,
                disk_free=disk.free,
                timestamp=datetime.now()
            )
            
            # 保存系统信息
            await self.system_repo.save_system_info(system_info)
            
            # 确定系统状态
            status = self._determine_system_status(system_info)
            
            return {
                "status": status.value,
                "cpu_usage": cpu_percent,
                "memory_usage": memory.percent,
                "memory_total": memory.total,
                "memory_available": memory.available,
                "disk_usage": disk.percent,
                "disk_total": disk.total,
                "disk_free": disk.free,
                "timestamp": datetime.now(),
                "uptime": self._get_uptime()
            }
            
        except Exception as e:
            logger.error(f"获取系统状态失败: {str(e)}")
            return {
                "status": SystemStatus.ERROR.value,
                "error": str(e),
                "timestamp": datetime.now()
            }
    
    def _determine_system_status(self, system_info: SystemInfo) -> SystemStatus:
        """
        根据系统信息确定系统状态
        
        Args:
            system_info: 系统信息
            
        Returns:
            SystemStatus: 系统状态
        """
        # 检查CPU使用率
        if system_info.cpu_usage > 90:
            return SystemStatus.ERROR
        elif system_info.cpu_usage > 80:
            return SystemStatus.WARNING
        
        # 检查内存使用率
        if system_info.memory_usage > 90:
            return SystemStatus.ERROR
        elif system_info.memory_usage > 80:
            return SystemStatus.WARNING
        
        # 检查磁盘使用率
        if system_info.disk_usage > 95:
            return SystemStatus.ERROR
        elif system_info.disk_usage > 85:
            return SystemStatus.WARNING
        
        return SystemStatus.HEALTHY
    
    def _get_uptime(self) -> float:
        """获取系统运行时间（秒）"""
        try:
            boot_time = psutil.boot_time()
            return datetime.now().timestamp() - boot_time
        except Exception:
            return 0.0
    
    async def get_system_health(self) -> Dict[str, Any]:
        """
        获取系统健康检查信息
        
        Returns:
            Dict: 系统健康信息
        """
        try:
            status_info = await self.get_system_status()
            
            # 检查各个组件状态
            components = {
                "api": "healthy",  # API服务正常运行
                "detection": "healthy",  # 检测服务状态
                "camera": "healthy",  # 摄像头服务状态
                "storage": "healthy"  # 存储服务状态
            }
            
            # 根据系统资源使用情况调整组件状态
            if status_info["cpu_usage"] > 90:
                components["detection"] = "warning"
            
            if status_info["memory_usage"] > 90:
                components["api"] = "warning"
                components["detection"] = "warning"
            
            if status_info["disk_usage"] > 95:
                components["storage"] = "error"
            
            overall_status = "healthy"
            if any(status == "error" for status in components.values()):
                overall_status = "error"
            elif any(status == "warning" for status in components.values()):
                overall_status = "warning"
            
            return {
                "status": overall_status,
                "components": components,
                "system": {
                    "cpu_usage": status_info["cpu_usage"],
                    "memory_usage": status_info["memory_usage"],
                    "disk_usage": status_info["disk_usage"]
                },
                "timestamp": datetime.now(),
                "uptime": status_info.get("uptime", 0)
            }
            
        except Exception as e:
            logger.error(f"获取系统健康信息失败: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now()
            }
    
    async def log_event(
        self, 
        level: str, 
        message: str, 
        category: str = "system",
        details: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        记录系统事件日志
        
        Args:
            level: 日志级别 (info, warning, error)
            message: 日志消息
            category: 日志分类
            details: 详细信息
            
        Returns:
            bool: 记录是否成功
        """
        try:
            await self.log_repo.add_log(
                level=level,
                message=message,
                category=category,
                details=details or {}
            )
            return True
            
        except Exception as e:
            logger.error(f"记录日志失败: {str(e)}")
            return False
    
    async def get_logs(self, query: LogQueryRequest) -> Dict[str, Any]:
        """
        获取系统日志
        
        Args:
            query: 日志查询请求
            
        Returns:
            Dict: 日志查询结果
        """
        try:
            # 设置默认时间范围
            end_time = query.end_time or datetime.now()
            start_time = query.start_time or (end_time - timedelta(days=1))
            
            # 查询日志
            logs = await self.log_repo.get_logs(
                start_time=start_time,
                end_time=end_time,
                level=query.level,
                category=query.category,
                limit=query.limit,
                offset=query.offset
            )
            
            # 获取总数
            total = await self.log_repo.count_logs(
                start_time=start_time,
                end_time=end_time,
                level=query.level,
                category=query.category
            )
            
            return {
                "logs": [
                    {
                        "id": log.id,
                        "timestamp": log.timestamp,
                        "level": log.level,
                        "message": log.message,
                        "category": log.category,
                        "details": log.details
                    }
                    for log in logs
                ],
                "total": total,
                "page": (query.offset // query.limit) + 1 if query.limit > 0 else 1,
                "page_size": query.limit,
                "start_time": start_time,
                "end_time": end_time
            }
            
        except Exception as e:
            logger.error(f"获取日志失败: {str(e)}")
            return {
                "logs": [],
                "total": 0,
                "error": str(e)
            }
    
    async def clear_old_logs(self, days: int = 30) -> Dict[str, Any]:
        """
        清理旧日志
        
        Args:
            days: 保留天数
            
        Returns:
            Dict: 清理结果
        """
        try:
            cutoff_time = datetime.now() - timedelta(days=days)
            deleted_count = await self.log_repo.delete_logs_before(cutoff_time)
            
            await self.log_event(
                level="info",
                message=f"清理了 {deleted_count} 条旧日志",
                category="maintenance",
                details={"days": days, "cutoff_time": cutoff_time}
            )
            
            return {
                "success": True,
                "deleted_count": deleted_count,
                "cutoff_time": cutoff_time
            }
            
        except Exception as e:
            logger.error(f"清理旧日志失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_system_metrics(self, hours: int = 24) -> Dict[str, Any]:
        """
        获取系统性能指标
        
        Args:
            hours: 查询小时数
            
        Returns:
            Dict: 系统性能指标
        """
        try:
            end_time = datetime.now()
            start_time = end_time - timedelta(hours=hours)
            
            # 获取历史系统信息
            metrics = await self.system_repo.get_system_metrics(start_time, end_time)
            
            if not metrics:
                return {
                    "metrics": [],
                    "summary": {
                        "avg_cpu": 0,
                        "avg_memory": 0,
                        "avg_disk": 0,
                        "max_cpu": 0,
                        "max_memory": 0,
                        "max_disk": 0
                    },
                    "period": {
                        "start_time": start_time,
                        "end_time": end_time,
                        "hours": hours
                    }
                }
            
            # 计算统计信息
            cpu_values = [m.cpu_usage for m in metrics]
            memory_values = [m.memory_usage for m in metrics]
            disk_values = [m.disk_usage for m in metrics]
            
            summary = {
                "avg_cpu": sum(cpu_values) / len(cpu_values),
                "avg_memory": sum(memory_values) / len(memory_values),
                "avg_disk": sum(disk_values) / len(disk_values),
                "max_cpu": max(cpu_values),
                "max_memory": max(memory_values),
                "max_disk": max(disk_values),
                "min_cpu": min(cpu_values),
                "min_memory": min(memory_values),
                "min_disk": min(disk_values)
            }
            
            return {
                "metrics": [
                    {
                        "timestamp": m.timestamp,
                        "cpu_usage": m.cpu_usage,
                        "memory_usage": m.memory_usage,
                        "disk_usage": m.disk_usage
                    }
                    for m in metrics
                ],
                "summary": summary,
                "period": {
                    "start_time": start_time,
                    "end_time": end_time,
                    "hours": hours
                }
            }
            
        except Exception as e:
            logger.error(f"获取系统指标失败: {str(e)}")
            return {
                "metrics": [],
                "error": str(e)
            }