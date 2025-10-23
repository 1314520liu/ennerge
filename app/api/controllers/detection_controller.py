"""
检测控制器
处理人员检测相关的HTTP请求
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict, Any

from app.dto.requests import BatchDetectionRequest
from app.dto.responses import DetectionResponse, BatchDetectionResponse
from app.services import DetectionService
from app.api.auth import api_key_auth
from app.api.dependencies import get_detection_service

detection_router = APIRouter(tags=["检测"])


@detection_router.get("/detect", response_model=DetectionResponse)
async def detect(
    detection_service: DetectionService = Depends(get_detection_service)
):
    """
    检测教室是否有人
    """
    try:
        result = await detection_service.detect_single_camera()
        
        return DetectionResponse(
            status=result["status"],
            confidence=result["confidence"],
            timestamp=result["timestamp"],
            camera_id=result.get("camera_id", "default"),
            message=result.get("message", "检测完成")
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"检测失败: {str(e)}"
        )


@detection_router.post("/detect/batch", response_model=BatchDetectionResponse)
async def batch_detect_person(
    request: BatchDetectionRequest,
    detection_service: DetectionService = Depends(get_detection_service),
    api_key: str = Depends(api_key_auth)
):
    """
    批量检测多个摄像头中是否有人
    """
    try:
        # 验证输入
        if not request.cameras or len(request.cameras) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="摄像头列表不能为空"
            )
        
        if len(request.cameras) > 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="摄像头数量不能超过20个"
            )
        
        # 调用服务层进行批量检测
        result = await detection_service.detect_batch_cameras(request)
        
        return BatchDetectionResponse(
            results=[
                {
                    "camera_id": r["camera_id"],
                    "rtsp_url": r["rtsp_url"],
                    "status": r.get("status"),
                    "confidence": r.get("confidence"),
                    "timestamp": r["timestamp"],
                    "error": r.get("error"),
                    "name": r.get("name"),
                    "location": r.get("location")
                }
                for r in result["results"]
            ],
            total_cameras=result["total_cameras"],
            successful_detections=result["successful_detections"],
            failed_detections=result["failed_detections"],
            detection_timestamp=result["detection_timestamp"],
            message=result.get("message", "批量检测完成")
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量检测失败: {str(e)}"
        )