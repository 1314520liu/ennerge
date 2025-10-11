import os
import time
import glob
from datetime import datetime
from typing import Dict, Any, List, Optional

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.core.detector import get_detector
from app.core.camera import get_camera_manager, get_multi_camera_manager
from app.api.auth import api_key_auth

# 定义路由
detection_router = APIRouter(tags=["检测"])
camera_router = APIRouter(tags=["摄像头"])
system_router = APIRouter(tags=["系统"])
logs_router = APIRouter(tags=["日志"])

# 模型定义
class DetectionResponse(BaseModel):
    status: int  # 0表示无人，1表示有人
    confidence: float
    timestamp: str

class CameraConfig(BaseModel):
    rtsp_url: str

class CameraResponse(BaseModel):
    success: bool
    message: str

class SystemStatus(BaseModel):
    status: str
    uptime: int
    camera_status: str
    last_detection_time: str

class LogFile(BaseModel):
    filename: str
    size: int
    modified_time: str

class LogResponse(BaseModel):
    files: List[LogFile]
    total_count: int

# 多摄像头相关模型
class CameraConfig(BaseModel):
    rtsp_url: str
    camera_id: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None

class BatchDetectionRequest(BaseModel):
    cameras: List[CameraConfig]
    options: Optional[Dict[str, Any]] = {
        "timeout": 10,
        "parallel": True,
        "fail_fast": False
    }

class SingleDetectionResult(BaseModel):
    camera_id: str
    rtsp_url: str
    status: Optional[int] = None  # 0表示无人，1表示有人，None表示检测失败
    confidence: Optional[float] = None
    timestamp: str
    error: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None

class BatchDetectionResponse(BaseModel):
    results: List[SingleDetectionResult]
    total_cameras: int
    successful_detections: int
    failed_detections: int
    detection_timestamp: str

# 系统启动时间
START_TIME = time.time()
LAST_DETECTION_TIME = datetime.now().isoformat()

# 检测路由
@detection_router.get("/detect", response_model=DetectionResponse)
async def detect():
    """
    检测教室是否有人
    """
    global LAST_DETECTION_TIME
    
    try:
        detector = get_detector()
        camera_manager = get_camera_manager()
        
        # 获取当前帧
        frame = camera_manager.get_frame()
        if frame is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="无法获取摄像头画面",
            )
        
        # 执行检测
        has_person, confidence = detector.detect_person(frame)
        
        # 更新最后检测时间
        LAST_DETECTION_TIME = datetime.now().isoformat()
        
        return {
            "status": 1 if has_person else 0,
            "confidence": confidence,
            "timestamp": LAST_DETECTION_TIME,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"检测失败: {str(e)}",
        )

@detection_router.post("/detect/batch", response_model=BatchDetectionResponse)
async def batch_detect_person(
    request: BatchDetectionRequest,
    api_key: str = Depends(api_key_auth)
):
    """
    批量检测多个摄像头中是否有人
    """
    try:
        multi_camera_manager = get_multi_camera_manager()
        detector = get_detector()
        
        # 验证输入
        if not request.cameras or len(request.cameras) == 0:
            raise HTTPException(status_code=400, detail="摄像头列表不能为空")
        
        if len(request.cameras) > 20:  # 限制最大摄像头数量
            raise HTTPException(status_code=400, detail="摄像头数量不能超过20个")
        
        # 准备摄像头配置
        camera_configs = {}
        for i, camera in enumerate(request.cameras):
            camera_id = camera.camera_id or f"camera_{i+1}"
            camera_configs[camera_id] = {
                "rtsp_url": camera.rtsp_url,
                "name": camera.name,
                "location": camera.location
            }
        
        # 获取选项
        options = request.options or {}
        timeout = options.get("timeout", 10)
        parallel = options.get("parallel", True)
        fail_fast = options.get("fail_fast", False)
        
        # 连接摄像头
        await multi_camera_manager.connect_cameras(camera_configs)
        
        # 获取帧并进行检测
        frames = await multi_camera_manager.get_frames(
            list(camera_configs.keys()),
            timeout=timeout
        )
        
        results = []
        successful_count = 0
        failed_count = 0
        detection_time = datetime.now().isoformat()
        
        for camera_id, frame_data in frames.items():
            camera_config = camera_configs[camera_id]
            result = SingleDetectionResult(
                camera_id=camera_id,
                rtsp_url=camera_config["rtsp_url"],
                timestamp=detection_time,
                name=camera_config.get("name"),
                location=camera_config.get("location")
            )
            
            if frame_data["success"] and frame_data["frame"] is not None:
                try:
                    # 进行人员检测
                    detection_result = detector.detect_person(frame_data["frame"])
                    result.status = detection_result["status"]
                    result.confidence = detection_result["confidence"]
                    successful_count += 1
                except Exception as e:
                    result.error = f"检测失败: {str(e)}"
                    failed_count += 1
            else:
                result.error = frame_data.get("error", "无法获取摄像头画面")
                failed_count += 1
            
            results.append(result)
            
            # 如果启用了fail_fast且有失败，立即停止
            if fail_fast and result.error:
                break
        
        return BatchDetectionResponse(
            results=results,
            total_cameras=len(request.cameras),
            successful_detections=successful_count,
            failed_detections=failed_count,
            detection_timestamp=detection_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量检测失败: {str(e)}"
        )

# 摄像头路由
@camera_router.post("/camera/config", response_model=CameraResponse)
async def update_camera_config(config: CameraConfig):
    """
    更新摄像头配置
    """
    try:
        camera_manager = get_camera_manager()
        success = camera_manager.update_rtsp_url(config.rtsp_url)
        
        if success:
            return {
                "success": True,
                "message": "摄像头配置已更新",
            }
        else:
            return {
                "success": False,
                "message": "摄像头配置更新失败",
            }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新摄像头配置失败: {str(e)}",
        )

# 系统状态路由
@system_router.get("/system/status", response_model=SystemStatus)
async def get_system_status():
    """
    获取系统状态
    """
    try:
        camera_manager = get_camera_manager()
        camera_status = "connected" if camera_manager.is_connected() else "disconnected"
        
        return {
            "status": "running",
            "uptime": int(time.time() - START_TIME),
            "camera_status": camera_status,
            "last_detection_time": LAST_DETECTION_TIME,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统状态失败: {str(e)}",
        )

# 日志路由
@logs_router.get("/logs", response_model=LogResponse)
async def get_log_files():
    """
    获取日志文件列表
    """
    try:
        logs_dir = "logs"
        if not os.path.exists(logs_dir):
            return LogResponse(files=[], total_count=0)
        
        log_files = []
        for file_path in glob.glob(os.path.join(logs_dir, "*.log*")):
            if os.path.isfile(file_path):
                stat = os.stat(file_path)
                log_files.append(LogFile(
                    filename=os.path.basename(file_path),
                    size=stat.st_size,
                    modified_time=datetime.fromtimestamp(stat.st_mtime).isoformat()
                ))
        
        # 按修改时间排序，最新的在前
        log_files.sort(key=lambda x: x.modified_time, reverse=True)
        
        return LogResponse(
            files=log_files,
            total_count=len(log_files)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取日志文件列表失败: {str(e)}"
        )

@logs_router.get("/logs/{filename}")
async def get_log_content(filename: str, lines: int = 100, tail: bool = True):
    """
    获取指定日志文件的内容
    
    Args:
        filename: 日志文件名
        lines: 返回的行数，默认100行
        tail: 是否从文件末尾开始读取，默认True
    """
    try:
        log_path = os.path.join("logs", filename)
        
        # 安全检查，防止路径遍历攻击
        if not os.path.exists(log_path) or ".." in filename:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日志文件不存在"
            )
        
        with open(log_path, 'r', encoding='utf-8') as f:
            if tail:
                # 读取文件末尾指定行数
                all_lines = f.readlines()
                content_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
            else:
                # 读取文件开头指定行数
                content_lines = []
                for i, line in enumerate(f):
                    if i >= lines:
                        break
                    content_lines.append(line)
        
        return {
            "filename": filename,
            "lines_count": len(content_lines),
            "content": "".join(content_lines),
            "timestamp": datetime.now().isoformat()
        }
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日志文件不存在"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"读取日志文件失败: {str(e)}"
        )

@logs_router.get("/logs/{filename}/stream")
async def stream_log_content(filename: str):
    """
    实时流式读取日志文件内容
    """
    try:
        log_path = os.path.join("logs", filename)
        
        # 安全检查
        if not os.path.exists(log_path) or ".." in filename:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日志文件不存在"
            )
        
        def generate():
            with open(log_path, 'r', encoding='utf-8') as f:
                # 先读取现有内容
                f.seek(0, 2)  # 移动到文件末尾
                while True:
                    line = f.readline()
                    if line:
                        yield f"data: {line}\n\n"
                    else:
                        time.sleep(0.1)  # 等待新内容
        
        return StreamingResponse(
            generate(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"流式读取日志失败: {str(e)}"
        )