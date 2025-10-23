"""
系统控制器
处理系统状态和健康检查相关的HTTP请求
"""
from fastapi import APIRouter, HTTPException, status, Depends

from app.dto.responses import SystemStatusResponse, HealthCheckResponse
from app.services import SystemService
from app.api.dependencies import get_system_service

system_router = APIRouter(tags=["系统"])


@system_router.get("/system/status", response_model=SystemStatusResponse)
async def get_system_status(
    system_service: SystemService = Depends(get_system_service)
):
    """
    获取系统状态
    """
    try:
        status_info = await system_service.get_system_status()
        
        return SystemStatusResponse(
            status=status_info["status"],
            cpu_usage=status_info["cpu_usage"],
            memory_usage=status_info["memory_usage"],
            memory_total=status_info["memory_total"],
            memory_available=status_info["memory_available"],
            disk_usage=status_info["disk_usage"],
            disk_total=status_info["disk_total"],
            disk_free=status_info["disk_free"],
            uptime=status_info["uptime"],
            timestamp=status_info["timestamp"],
            success=True,
            message="获取系统状态成功"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统状态失败: {str(e)}"
        )


@system_router.get("/health", response_model=HealthCheckResponse)
async def health_check(
    system_service: SystemService = Depends(get_system_service)
):
    """
    系统健康检查
    """
    try:
        health_info = await system_service.get_system_health()
        
        return HealthCheckResponse(
            status=health_info["status"],
            components=health_info["components"],
            system_metrics=health_info["system"],
            uptime=health_info["uptime"],
            timestamp=health_info["timestamp"],
            success=True,
            message="健康检查完成"
        )
        
    except Exception as e:
        # 健康检查失败时返回错误状态
        return HealthCheckResponse(
            status="error",
            components={
                "api": "error",
                "detection": "unknown",
                "camera": "unknown",
                "storage": "unknown"
            },
            system_metrics={
                "cpu_usage": 0,
                "memory_usage": 0,
                "disk_usage": 0
            },
            uptime=0,
            timestamp=None,
            success=False,
            message=f"健康检查失败: {str(e)}"
        )


@system_router.get("/system/metrics")
async def get_system_metrics(
    hours: int = 24,
    system_service: SystemService = Depends(get_system_service)
):
    """
    获取系统性能指标
    """
    try:
        if hours <= 0 or hours > 168:  # 限制最大7天
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="时间范围必须在1-168小时之间"
            )
        
        metrics = await system_service.get_system_metrics(hours)
        
        return {
            "success": True,
            "message": "获取系统指标成功",
            "data": metrics
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统指标失败: {str(e)}"
        )