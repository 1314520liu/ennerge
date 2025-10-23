"""
摄像头控制器
处理摄像头管理相关的HTTP请求
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List

from app.dto.requests import CameraConfigRequest
from app.dto.responses import CameraStatusResponse, BaseResponse
from app.services import CameraService
from app.api.dependencies import get_camera_service

camera_router = APIRouter(tags=["摄像头"])


@camera_router.post("/camera/config", response_model=BaseResponse)
async def update_camera_config(
    config: CameraConfigRequest,
    camera_service: CameraService = Depends(get_camera_service)
):
    """
    更新摄像头配置
    """
    try:
        # 如果是默认摄像头配置更新（兼容旧API）
        if not hasattr(config, 'camera_id') or not config.camera_id:
            success = await camera_service.update_default_camera(config.rtsp_url)
            return BaseResponse(
                success=success,
                message="摄像头配置已更新" if success else "摄像头配置更新失败"
            )
        
        # 更新指定摄像头配置
        camera = await camera_service.update_camera_config(
            config.camera_id,
            config.rtsp_url
        )
        
        return BaseResponse(
            success=True,
            message="摄像头配置已更新",
            data={
                "camera_id": camera.id,
                "rtsp_url": camera.rtsp_url,
                "updated_at": camera.updated_at
            }
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新摄像头配置失败: {str(e)}"
        )


@camera_router.post("/camera", response_model=BaseResponse)
async def create_camera(
    config: CameraConfigRequest,
    camera_service: CameraService = Depends(get_camera_service)
):
    """
    创建新摄像头
    """
    try:
        camera = await camera_service.create_camera(
            camera_id=config.camera_id,
            name=config.name or f"摄像头_{config.camera_id}",
            rtsp_url=config.rtsp_url,
            location=config.location
        )
        
        return BaseResponse(
            success=True,
            message="摄像头创建成功",
            data={
                "camera_id": camera.id,
                "name": camera.name,
                "rtsp_url": camera.rtsp_url,
                "location": camera.location,
                "created_at": camera.created_at
            }
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建摄像头失败: {str(e)}"
        )


@camera_router.get("/camera/{camera_id}", response_model=CameraStatusResponse)
async def get_camera_status(
    camera_id: str,
    camera_service: CameraService = Depends(get_camera_service)
):
    """
    获取指定摄像头状态
    """
    try:
        status_info = await camera_service.get_camera_status(camera_id)
        
        if status_info.get("status") == "not_found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="摄像头不存在"
            )
        
        return CameraStatusResponse(
            camera_id=status_info["camera_id"],
            name=status_info["name"],
            rtsp_url=status_info["rtsp_url"],
            location=status_info.get("location"),
            status=status_info["status"],
            last_connected_at=status_info.get("last_connected_at"),
            created_at=status_info["created_at"],
            updated_at=status_info["updated_at"],
            success=True,
            message="获取摄像头状态成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取摄像头状态失败: {str(e)}"
        )


@camera_router.get("/cameras", response_model=List[CameraStatusResponse])
async def get_all_cameras(
    camera_service: CameraService = Depends(get_camera_service)
):
    """
    获取所有摄像头状态
    """
    try:
        status_list = await camera_service.get_all_camera_status()
        
        return [
            CameraStatusResponse(
                camera_id=status["camera_id"],
                name=status["name"],
                rtsp_url=status["rtsp_url"],
                location=status.get("location"),
                status=status["status"],
                last_connected_at=status.get("last_connected_at"),
                created_at=status["created_at"],
                updated_at=status["updated_at"],
                success=True,
                message="获取摄像头状态成功"
            )
            for status in status_list
        ]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取摄像头列表失败: {str(e)}"
        )


@camera_router.delete("/camera/{camera_id}", response_model=BaseResponse)
async def delete_camera(
    camera_id: str,
    camera_service: CameraService = Depends(get_camera_service)
):
    """
    删除摄像头
    """
    try:
        success = await camera_service.delete_camera(camera_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="摄像头不存在"
            )
        
        return BaseResponse(
            success=True,
            message="摄像头删除成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除摄像头失败: {str(e)}"
        )


@camera_router.post("/camera/test", response_model=BaseResponse)
async def test_camera_connection(
    config: CameraConfigRequest,
    camera_service: CameraService = Depends(get_camera_service)
):
    """
    测试摄像头连接
    """
    try:
        result = await camera_service.test_camera_connection(config.rtsp_url)
        
        return BaseResponse(
            success=result["success"],
            message=result["message"],
            data={
                "rtsp_url": result["rtsp_url"],
                "timestamp": result["timestamp"]
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"测试摄像头连接失败: {str(e)}"
        )