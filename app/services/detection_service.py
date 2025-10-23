"""
检测服务
封装人体检测相关的业务逻辑
"""
import logging
import asyncio
import time
from typing import List, Optional, Dict, Any
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from app.domain.entities import (
    Camera, DetectionResult, BatchDetectionRequest, BatchDetectionResult
)
from app.domain.value_objects import Confidence, BoundingBox
from app.repositories.interfaces import ICameraRepository, IDetectionRepository, ISystemRepository
from app.core.detector import get_detector
from app.core.camera import get_camera_manager, get_multi_camera_manager

logger = logging.getLogger(__name__)


class DetectionService:
    """检测服务类"""
    
    def __init__(
        self,
        camera_repo: ICameraRepository,
        detection_repo: IDetectionRepository,
        system_repo: ISystemRepository
    ):
        self.camera_repo = camera_repo
        self.detection_repo = detection_repo
        self.system_repo = system_repo
        self.detector = get_detector()
        self.camera_manager = get_camera_manager()
        self.multi_camera_manager = get_multi_camera_manager()
    
    async def detect_single_camera(self, camera_id: Optional[str] = None) -> DetectionResult:
        """
        单摄像头检测
        
        Args:
            camera_id: 摄像头ID，如果为None则使用默认摄像头
            
        Returns:
            DetectionResult: 检测结果
        """
        try:
            # 获取摄像头
            if camera_id:
                camera = await self.camera_repo.get_by_id(camera_id)
                if not camera:
                    raise ValueError(f"摄像头不存在: {camera_id}")
            else:
                camera = await self.camera_repo.get_default_camera()
                if not camera:
                    # 创建默认摄像头
                    camera = Camera(
                        id="default",
                        name="默认摄像头",
                        rtsp_url=self.camera_manager.rtsp_url
                    )
                    await self.camera_repo.save(camera)
            
            # 获取视频帧
            frame = self.camera_manager.get_frame()
            if frame is None:
                error_msg = "无法获取摄像头画面"
                logger.warning(error_msg)
                result = DetectionResult(
                    camera_id=camera.id,
                    has_person=False,
                    person_count=0,
                    confidence=0.0,
                    timestamp=datetime.now(),
                    error_message=error_msg
                )
                await self.detection_repo.save_result(result)
                return result
            
            # 执行检测
            has_person, confidence = self.detector.detect_person(frame)
            person_count = 1 if has_person else 0
            
            # 创建检测结果
            result = DetectionResult(
                camera_id=camera.id,
                has_person=has_person,
                person_count=person_count,
                confidence=confidence,
                timestamp=datetime.now()
            )
            
            # 保存结果
            await self.detection_repo.save_result(result)
            await self.system_repo.update_last_detection_time(result.timestamp)
            
            logger.info(f"检测完成 - 摄像头: {camera.id}, 有人: {has_person}, 置信度: {confidence:.2f}")
            return result
            
        except Exception as e:
            error_msg = f"检测失败: {str(e)}"
            logger.error(error_msg)
            result = DetectionResult(
                camera_id=camera_id or "unknown",
                has_person=False,
                person_count=0,
                confidence=0.0,
                timestamp=datetime.now(),
                error_message=error_msg
            )
            await self.detection_repo.save_result(result)
            return result
    
    async def detect_batch_cameras(self, request: BatchDetectionRequest) -> BatchDetectionResult:
        """
        批量摄像头检测
        
        Args:
            request: 批量检测请求
            
        Returns:
            BatchDetectionResult: 批量检测结果
        """
        start_time = time.time()
        results = []
        successful_count = 0
        failed_count = 0
        
        try:
            if request.parallel:
                # 并行检测
                results = await self._detect_parallel(request.cameras, request.timeout, request.fail_fast)
            else:
                # 串行检测
                results = await self._detect_sequential(request.cameras, request.timeout, request.fail_fast)
            
            # 统计结果
            for result in results:
                if result.error_message is None:
                    successful_count += 1
                else:
                    failed_count += 1
            
            # 保存所有结果
            for result in results:
                await self.detection_repo.save_result(result)
            
            # 更新系统最后检测时间
            if results:
                latest_time = max(result.timestamp for result in results)
                await self.system_repo.update_last_detection_time(latest_time)
            
            execution_time = time.time() - start_time
            
            batch_result = BatchDetectionResult(
                results=results,
                total_cameras=len(request.cameras),
                successful_detections=successful_count,
                failed_detections=failed_count,
                execution_time=execution_time,
                timestamp=datetime.now()
            )
            
            logger.info(f"批量检测完成 - 总数: {len(request.cameras)}, 成功: {successful_count}, 失败: {failed_count}")
            return batch_result
            
        except Exception as e:
            error_msg = f"批量检测失败: {str(e)}"
            logger.error(error_msg)
            
            execution_time = time.time() - start_time
            return BatchDetectionResult(
                results=results,
                total_cameras=len(request.cameras),
                successful_detections=successful_count,
                failed_detections=failed_count,
                execution_time=execution_time,
                timestamp=datetime.now()
            )
    
    async def _detect_parallel(
        self, 
        cameras: List[Camera], 
        timeout: int, 
        fail_fast: bool
    ) -> List[DetectionResult]:
        """并行检测多个摄像头"""
        results = []
        
        # 准备摄像头配置
        camera_configs = [
            {
                "rtsp_url": camera.rtsp_url,
                "camera_id": camera.id,
                "name": camera.name
            }
            for camera in cameras
        ]
        
        # 使用多摄像头管理器获取帧
        frames_result = self.multi_camera_manager.get_multiple_frames(camera_configs)
        
        # 并行执行检测
        with ThreadPoolExecutor(max_workers=min(len(cameras), 10)) as executor:
            future_to_camera = {}
            
            for camera in cameras:
                frame_data = frames_result.get(camera.id, {})
                frame = frame_data.get('frame')
                error = frame_data.get('error')
                
                if frame is not None:
                    future = executor.submit(self._detect_single_frame, camera, frame)
                    future_to_camera[future] = camera
                else:
                    # 创建错误结果
                    result = DetectionResult(
                        camera_id=camera.id,
                        has_person=False,
                        person_count=0,
                        confidence=0.0,
                        timestamp=datetime.now(),
                        error_message=error or "无法获取摄像头画面"
                    )
                    results.append(result)
            
            # 收集结果
            for future in as_completed(future_to_camera, timeout=timeout):
                try:
                    result = future.result()
                    results.append(result)
                    
                    if fail_fast and result.error_message:
                        # 取消其他任务
                        for f in future_to_camera:
                            if not f.done():
                                f.cancel()
                        break
                        
                except Exception as e:
                    camera = future_to_camera[future]
                    result = DetectionResult(
                        camera_id=camera.id,
                        has_person=False,
                        person_count=0,
                        confidence=0.0,
                        timestamp=datetime.now(),
                        error_message=f"检测异常: {str(e)}"
                    )
                    results.append(result)
        
        return results
    
    async def _detect_sequential(
        self, 
        cameras: List[Camera], 
        timeout: int, 
        fail_fast: bool
    ) -> List[DetectionResult]:
        """串行检测多个摄像头"""
        results = []
        
        for camera in cameras:
            try:
                # 获取单个摄像头的帧
                frame_data = self.multi_camera_manager.get_frame(camera.rtsp_url, camera.id)
                frame = frame_data.get('frame')
                error = frame_data.get('error')
                
                if frame is not None:
                    result = self._detect_single_frame(camera, frame)
                else:
                    result = DetectionResult(
                        camera_id=camera.id,
                        has_person=False,
                        person_count=0,
                        confidence=0.0,
                        timestamp=datetime.now(),
                        error_message=error or "无法获取摄像头画面"
                    )
                
                results.append(result)
                
                if fail_fast and result.error_message:
                    break
                    
            except Exception as e:
                result = DetectionResult(
                    camera_id=camera.id,
                    has_person=False,
                    person_count=0,
                    confidence=0.0,
                    timestamp=datetime.now(),
                    error_message=f"检测异常: {str(e)}"
                )
                results.append(result)
                
                if fail_fast:
                    break
        
        return results
    
    def _detect_single_frame(self, camera: Camera, frame) -> DetectionResult:
        """检测单个帧"""
        try:
            has_person, confidence = self.detector.detect_person(frame)
            person_count = 1 if has_person else 0
            
            return DetectionResult(
                camera_id=camera.id,
                has_person=has_person,
                person_count=person_count,
                confidence=confidence,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            return DetectionResult(
                camera_id=camera.id,
                has_person=False,
                person_count=0,
                confidence=0.0,
                timestamp=datetime.now(),
                error_message=f"检测失败: {str(e)}"
            )
    
    async def get_detection_history(
        self, 
        camera_id: str, 
        limit: int = 100
    ) -> List[DetectionResult]:
        """获取检测历史"""
        return await self.detection_repo.get_results_by_camera(camera_id, limit=limit)
    
    async def get_latest_detection(self, camera_id: str) -> Optional[DetectionResult]:
        """获取最新检测结果"""
        return await self.detection_repo.get_latest_result(camera_id)