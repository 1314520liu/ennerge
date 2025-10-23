"""
摄像头服务
封装摄像头管理相关的业务逻辑
"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.domain.entities import Camera, CameraStatus
from app.domain.value_objects import RTSPUrl
from app.repositories.interfaces import ICameraRepository
from app.core.camera import get_camera_manager, get_multi_camera_manager

logger = logging.getLogger(__name__)


class CameraService:
    """摄像头服务类"""
    
    def __init__(self, camera_repo: ICameraRepository):
        self.camera_repo = camera_repo
        self.camera_manager = get_camera_manager()
        self.multi_camera_manager = get_multi_camera_manager()
    
    async def get_camera_by_id(self, camera_id: str) -> Optional[Camera]:
        """根据ID获取摄像头"""
        return await self.camera_repo.get_by_id(camera_id)
    
    async def get_all_cameras(self) -> List[Camera]:
        """获取所有摄像头"""
        return await self.camera_repo.get_all()
    
    async def create_camera(
        self, 
        camera_id: str, 
        name: str, 
        rtsp_url: str, 
        location: Optional[str] = None
    ) -> Camera:
        """
        创建新摄像头
        
        Args:
            camera_id: 摄像头ID
            name: 摄像头名称
            rtsp_url: RTSP地址
            location: 摄像头位置
            
        Returns:
            Camera: 创建的摄像头实体
            
        Raises:
            ValueError: 当RTSP URL格式无效时
        """
        try:
            # 验证RTSP URL
            rtsp_url_obj = RTSPUrl(rtsp_url)
            
            # 检查摄像头是否已存在
            existing_camera = await self.camera_repo.get_by_id(camera_id)
            if existing_camera:
                raise ValueError(f"摄像头ID已存在: {camera_id}")
            
            # 创建摄像头实体
            camera = Camera(
                id=camera_id,
                name=name,
                rtsp_url=rtsp_url,
                location=location,
                status=CameraStatus.DISCONNECTED,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            # 保存到仓储
            saved_camera = await self.camera_repo.save(camera)
            
            logger.info(f"创建摄像头成功: {camera_id}")
            return saved_camera
            
        except Exception as e:
            logger.error(f"创建摄像头失败: {str(e)}")
            raise
    
    async def update_camera_config(self, camera_id: str, rtsp_url: str) -> Camera:
        """
        更新摄像头配置
        
        Args:
            camera_id: 摄像头ID
            rtsp_url: 新的RTSP地址
            
        Returns:
            Camera: 更新后的摄像头实体
        """
        try:
            # 验证RTSP URL
            rtsp_url_obj = RTSPUrl(rtsp_url)
            
            # 获取现有摄像头
            camera = await self.camera_repo.get_by_id(camera_id)
            if not camera:
                raise ValueError(f"摄像头不存在: {camera_id}")
            
            # 更新配置
            camera.rtsp_url = rtsp_url
            camera.updated_at = datetime.now()
            
            # 如果是默认摄像头，同时更新摄像头管理器
            default_camera = await self.camera_repo.get_default_camera()
            if default_camera and default_camera.id == camera_id:
                success = self.camera_manager.update_rtsp_url(rtsp_url)
                if not success:
                    logger.warning(f"更新摄像头管理器RTSP URL失败: {rtsp_url}")
            
            # 保存更新
            updated_camera = await self.camera_repo.update(camera)
            
            logger.info(f"更新摄像头配置成功: {camera_id}")
            return updated_camera
            
        except Exception as e:
            logger.error(f"更新摄像头配置失败: {str(e)}")
            raise
    
    async def delete_camera(self, camera_id: str) -> bool:
        """删除摄像头"""
        try:
            success = await self.camera_repo.delete(camera_id)
            if success:
                logger.info(f"删除摄像头成功: {camera_id}")
            else:
                logger.warning(f"摄像头不存在: {camera_id}")
            return success
            
        except Exception as e:
            logger.error(f"删除摄像头失败: {str(e)}")
            raise
    
    async def test_camera_connection(self, rtsp_url: str) -> Dict[str, Any]:
        """
        测试摄像头连接
        
        Args:
            rtsp_url: RTSP地址
            
        Returns:
            Dict: 连接测试结果
        """
        try:
            # 验证RTSP URL
            rtsp_url_obj = RTSPUrl(rtsp_url)
            
            # 使用多摄像头管理器测试连接
            test_id = f"test_{int(datetime.now().timestamp())}"
            frame_data = self.multi_camera_manager.get_frame(rtsp_url, test_id)
            
            if frame_data.get('frame') is not None:
                return {
                    "success": True,
                    "message": "连接成功",
                    "rtsp_url": rtsp_url,
                    "timestamp": datetime.now()
                }
            else:
                error = frame_data.get('error', '未知错误')
                return {
                    "success": False,
                    "message": f"连接失败: {error}",
                    "rtsp_url": rtsp_url,
                    "timestamp": datetime.now()
                }
                
        except Exception as e:
            logger.error(f"测试摄像头连接失败: {str(e)}")
            return {
                "success": False,
                "message": f"测试失败: {str(e)}",
                "rtsp_url": rtsp_url,
                "timestamp": datetime.now()
            }
    
    async def get_camera_status(self, camera_id: str) -> Dict[str, Any]:
        """
        获取摄像头状态
        
        Args:
            camera_id: 摄像头ID
            
        Returns:
            Dict: 摄像头状态信息
        """
        try:
            camera = await self.camera_repo.get_by_id(camera_id)
            if not camera:
                return {
                    "camera_id": camera_id,
                    "status": "not_found",
                    "message": "摄像头不存在"
                }
            
            # 检查实际连接状态
            if camera_id == "default" or camera.rtsp_url == self.camera_manager.rtsp_url:
                # 默认摄像头，使用单摄像头管理器
                is_connected = self.camera_manager.is_connected()
            else:
                # 其他摄像头，使用多摄像头管理器
                camera_status = self.multi_camera_manager.get_camera_status()
                is_connected = camera_status.get(camera_id, {}).get('connected', False)
            
            # 更新状态
            if is_connected:
                camera.mark_connected()
            else:
                camera.mark_disconnected()
            
            await self.camera_repo.update(camera)
            
            return {
                "camera_id": camera.id,
                "name": camera.name,
                "rtsp_url": camera.rtsp_url,
                "location": camera.location,
                "status": camera.status.value,
                "last_connected_at": camera.last_connected_at,
                "created_at": camera.created_at,
                "updated_at": camera.updated_at
            }
            
        except Exception as e:
            logger.error(f"获取摄像头状态失败: {str(e)}")
            return {
                "camera_id": camera_id,
                "status": "error",
                "message": f"获取状态失败: {str(e)}"
            }
    
    async def get_all_camera_status(self) -> List[Dict[str, Any]]:
        """获取所有摄像头状态"""
        try:
            cameras = await self.camera_repo.get_all()
            status_list = []
            
            for camera in cameras:
                status = await self.get_camera_status(camera.id)
                status_list.append(status)
            
            return status_list
            
        except Exception as e:
            logger.error(f"获取所有摄像头状态失败: {str(e)}")
            return []
    
    async def update_default_camera(self, rtsp_url: str) -> bool:
        """
        更新默认摄像头配置（兼容旧API）
        
        Args:
            rtsp_url: 新的RTSP地址
            
        Returns:
            bool: 更新是否成功
        """
        try:
            # 验证RTSP URL
            rtsp_url_obj = RTSPUrl(rtsp_url)
            
            # 获取或创建默认摄像头
            default_camera = await self.camera_repo.get_default_camera()
            if not default_camera:
                default_camera = Camera(
                    id="default",
                    name="默认摄像头",
                    rtsp_url=rtsp_url,
                    status=CameraStatus.DISCONNECTED
                )
                await self.camera_repo.save(default_camera)
            else:
                default_camera.rtsp_url = rtsp_url
                default_camera.updated_at = datetime.now()
                await self.camera_repo.update(default_camera)
            
            # 更新摄像头管理器
            success = self.camera_manager.update_rtsp_url(rtsp_url)
            
            if success:
                logger.info(f"更新默认摄像头配置成功: {rtsp_url}")
            else:
                logger.warning(f"更新摄像头管理器失败: {rtsp_url}")
            
            return success
            
        except Exception as e:
            logger.error(f"更新默认摄像头配置失败: {str(e)}")
            return False