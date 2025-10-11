import os
import cv2
import time
import logging
import threading
import asyncio
from typing import Optional, Dict, List, Tuple
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取日志记录器
logger = logging.getLogger(__name__)

# 单例摄像头管理器实例
_camera_manager_instance = None

# GStreamer配置
GST_LATENCY = os.getenv('GST_LATENCY', '0')
GST_DROP_ON_LATENCY = os.getenv('GST_DROP_ON_LATENCY', 'true')
GST_TCP_TIMEOUT = os.getenv('GST_TCP_TIMEOUT', '5000000')
GST_RETRY = os.getenv('GST_RETRY', '3')

class CameraManager:
    """
    摄像头管理器类，负责处理RTSP视频流
    """
    
    def __init__(self):
        """
        初始化摄像头管理器
        """
        # 加载配置
        self.rtsp_url = os.getenv("DEFAULT_RTSP_URL", "rtsp://10.112.7.81:554/live/ch4_1")
        self.max_reconnect_attempts = int(os.getenv("MAX_RECONNECT_ATTEMPTS", 5))
        self.reconnect_delay = int(os.getenv("RECONNECT_DELAY", 5))
        
        # 检查OpenCV是否支持GStreamer
        self.has_gstreamer = 'GStreamer' in cv2.getBuildInformation() and 'YES' in cv2.getBuildInformation().split('GStreamer:')[1].split('\n')[0]
        if self.has_gstreamer:
            logger.info("OpenCV支持GStreamer，将使用GStreamer管道处理RTSP流")
        else:
            logger.warning("OpenCV不支持GStreamer，将使用标准方式处理RTSP流，可能存在连接不稳定的问题")
        
        # 初始化变量
        self.cap = None
        self.connected = False
        self.last_frame = None
        self.lock = threading.Lock()
        self.running = True
        
        # 启动后台线程获取帧（包含连接逻辑）
        self.thread = threading.Thread(target=self._update_frame, daemon=True)
        self.thread.start()
    
    def _connect(self) -> bool:
        """
        连接到RTSP摄像头
        
        Returns:
            bool: 连接是否成功
        """
        try:
            logger.info(f"正在连接到摄像头: {self.rtsp_url}")
            
            # 释放现有连接（如果有）
            if self.cap is not None:
                self.cap.release()
            
            if self.has_gstreamer:
                # 创建GStreamer管道
                # 使用rtspsrc元素处理RTSP流，设置较低的延迟和超时参数
                # 使用rtpjitterbuffer设置低延迟和丢弃延迟帧
                # 使用rtph264depay和h264parse解析H.264流
                # 使用avdec_h264解码H.264流
                # 使用videoconvert转换为BGR格式（OpenCV使用的格式）
                gst_pipeline = (
                    f"rtspsrc location={self.rtsp_url} latency={GST_LATENCY} drop-on-latency={GST_DROP_ON_LATENCY} "
                    f"tcp-timeout={GST_TCP_TIMEOUT} retry={GST_RETRY} "
                    f"! rtpjitterbuffer latency={GST_LATENCY} drop-on-latency={GST_DROP_ON_LATENCY} "
                    f"! rtph264depay ! h264parse ! avdec_h264 "
                    f"! videoconvert ! video/x-raw,format=BGR "
                    f"! appsink drop=true max-buffers=1 sync=false"
                )
                
                logger.info(f"使用GStreamer管道: {gst_pipeline}")
                
                # 创建新连接，使用GStreamer管道
                self.cap = cv2.VideoCapture(gst_pipeline, cv2.CAP_GSTREAMER)
            else:
                # 强制使用FFmpeg后端连接RTSP
                logger.info(f"使用FFmpeg后端连接RTSP: {self.rtsp_url}")
                
                # 使用OpenCV连接RTSP，强制使用FFmpeg后端
                logger.info(f"连接RTSP摄像头: {self.rtsp_url}")
                self.cap = cv2.VideoCapture(self.rtsp_url, cv2.CAP_FFMPEG)
                
                # 设置连接参数（与独立脚本保持一致）
                self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000)  # 10秒超时
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # 减少缓冲区延迟
                
                # 检查连接是否成功
                if not self.cap.isOpened():
                    logger.error(f"无法连接到摄像头: {self.rtsp_url}")
                    self.connected = False
                    return False
                
                # 尝试读取一帧来验证连接
                ret, frame = self.cap.read()
                if not ret or frame is None:
                    logger.error(f"摄像头连接成功但无法读取帧: {self.rtsp_url}")
                    self.cap.release()
                    self.connected = False
                    return False
                
                # 将第一帧保存为last_frame
                with self.lock:
                    self.last_frame = frame.copy()
            
            logger.info("摄像头连接成功")
            self.connected = True
            return True
        
        except Exception as e:
            logger.error(f"连接摄像头时出错: {str(e)}")
            self.connected = False
            return False
    
    def _update_frame(self):
        """
        后台线程函数，持续获取摄像头帧
        """
        # 首次尝试连接
        self._connect()
        
        reconnect_attempts = 0
        consecutive_read_failures = 0
        max_read_failures = 3  # 连续读取失败的最大次数
        read_timeout = 2.0  # 读取帧的超时时间（秒）
        
        while self.running:
            try:
                if not self.connected or self.cap is None or not self.cap.isOpened():
                    # 尝试重新连接
                    if reconnect_attempts < self.max_reconnect_attempts:
                        logger.warning(f"摄像头连接断开，尝试重新连接 ({reconnect_attempts + 1}/{self.max_reconnect_attempts})")
                        reconnect_attempts += 1
                        time.sleep(self.reconnect_delay)
                        self._connect()
                    else:
                        logger.error("达到最大重连次数，停止重连")
                        time.sleep(5)  # 等待一段时间后再次检查
                        reconnect_attempts = 0
                    continue
                
                # 读取帧（带超时检测）
                start_time = time.time()
                ret, frame = self.cap.read()
                read_time = time.time() - start_time
                
                # 检查读取是否超时
                if read_time > read_timeout:
                    logger.warning(f"读取帧超时 ({read_time:.2f}秒)，可能是连接不稳定")
                    consecutive_read_failures += 1
                    
                    # 如果连续多次读取超时，尝试重新连接
                    if consecutive_read_failures >= max_read_failures:
                        logger.error(f"连续{max_read_failures}次读取超时，尝试重新连接")
                        self.connected = False
                        consecutive_read_failures = 0
                    
                    time.sleep(0.5)  # 短暂休眠后继续
                    continue
                
                if not ret:
                    logger.warning("无法读取帧，可能是连接断开")
                    consecutive_read_failures += 1
                    
                    # 如果连续多次读取失败，尝试重新连接
                    if consecutive_read_failures >= max_read_failures:
                        logger.error(f"连续{max_read_failures}次读取失败，尝试重新连接")
                        self.connected = False
                        consecutive_read_failures = 0
                    
                    time.sleep(0.5)  # 短暂休眠后继续
                    continue
                
                # 读取成功，重置失败计数
                consecutive_read_failures = 0
                
                # 更新最新帧
                with self.lock:
                    self.last_frame = frame
                    reconnect_attempts = 0  # 重置重连计数
                
                # 短暂休眠，减少CPU使用率
                time.sleep(0.01)
            
            except Exception as e:
                logger.error(f"更新帧时出错: {str(e)}")
                self.connected = False
                consecutive_read_failures += 1
                time.sleep(1)  # 出错后短暂休眠
    
    def get_frame(self):
        """
        获取最新的帧
        
        Returns:
            numpy.ndarray: 图像帧，如果没有可用帧则返回None
        """
        logger.debug("正在获取帧...")
        try:
            # 使用超时机制获取锁
            if self.lock.acquire(timeout=5.0):  # 5秒超时
                try:
                    logger.debug(f"获取锁成功，last_frame是否为空: {self.last_frame is None}")
                    if self.last_frame is not None:
                        frame_copy = self.last_frame.copy()
                        logger.debug("成功复制帧")
                        return frame_copy
                    logger.debug("last_frame为空")
                    return None
                finally:
                    self.lock.release()
            else:
                logger.error("获取帧时锁超时")
                return None
        except Exception as e:
            logger.error(f"获取帧时出错: {str(e)}")
            return None
    
    def update_rtsp_url(self, new_url: str) -> bool:
        """
        更新RTSP URL并重新连接
        
        Args:
            new_url: 新的RTSP URL
            
        Returns:
            bool: 更新是否成功
        """
        try:
            logger.info(f"更新摄像头URL: {new_url}")
            self.rtsp_url = new_url
            return self._connect()
        except Exception as e:
            logger.error(f"更新摄像头URL时出错: {str(e)}")
            return False
    

    def is_connected(self) -> bool:
        """
        检查摄像头是否已连接且可用
        """
        # 基本连接检查
        if not self.connected or self.cap is None or not self.cap.isOpened():
            return False
        
        # 帧可用性检查
        with self.lock:
            # 如果没有最近的帧，尝试读取一帧来验证连接
            if self.last_frame is None:
                try:
                    # 使用超时机制尝试读取一帧
                    # 注意：这里不会修改self.last_frame，只是为了验证连接
                    start_time = time.time()
                    ret, _ = self.cap.read()
                    
                    # 如果读取时间过长（超过2秒），认为连接不稳定
                    if time.time() - start_time > 2.0:
                        logger.warning("读取帧超时，连接可能不稳定")
                        return False
                    
                    return ret
                except Exception as e:
                    logger.error(f"验证连接时出错: {str(e)}")
                    return False
            
            # 如果有最近的帧，检查帧是否为空
            return self.last_frame is not None
    def release(self):
        """
        释放资源
        """
        logger.info("正在释放摄像头资源")
        self.running = False
        
        if self.thread.is_alive():
            self.thread.join(timeout=1.0)
        
        if self.cap is not None:
            self.cap.release()
        
        logger.info("摄像头资源已释放")

class CameraInstance:
    """
    单个摄像头实例类
    """
    
    def __init__(self, rtsp_url: str, camera_id: str = None):
        self.rtsp_url = rtsp_url
        self.camera_id = camera_id or rtsp_url
        self.cap = None
        self.connected = False
        self.last_frame = None
        self.lock = threading.Lock()
        self.running = True
        self.thread = None
        self.last_access_time = time.time()
        
        # GStreamer支持检查
        self.has_gstreamer = 'GStreamer' in cv2.getBuildInformation() and 'YES' in cv2.getBuildInformation().split('GStreamer:')[1].split('\n')[0]
        
        # 连接配置
        self.max_reconnect_attempts = int(os.getenv("MAX_RECONNECT_ATTEMPTS", 5))
        self.reconnect_delay = int(os.getenv("RECONNECT_DELAY", 5))
        
        # 启动连接
        self._connect()
        self._start_frame_thread()
    
    def _connect(self) -> bool:
        """
        连接到RTSP摄像头
        """
        try:
            logger.info(f"正在连接到摄像头: {self.camera_id} - {self.rtsp_url}")
            
            if self.cap is not None:
                self.cap.release()
            
            if self.has_gstreamer:
                gst_pipeline = (
                    f"rtspsrc location={self.rtsp_url} latency={GST_LATENCY} drop-on-latency={GST_DROP_ON_LATENCY} "
                    f"tcp-timeout={GST_TCP_TIMEOUT} retry={GST_RETRY} "
                    f"! rtpjitterbuffer latency={GST_LATENCY} drop-on-latency={GST_DROP_ON_LATENCY} "
                    f"! rtph264depay ! h264parse ! avdec_h264 "
                    f"! videoconvert ! video/x-raw,format=BGR "
                    f"! appsink drop=true max-buffers=1 sync=false"
                )
                self.cap = cv2.VideoCapture(gst_pipeline, cv2.CAP_GSTREAMER)
            else:
                # 强制使用FFmpeg后端连接RTSP
                self.cap = cv2.VideoCapture(self.rtsp_url, cv2.CAP_FFMPEG)
                # 设置网络超时（毫秒）
                self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000)
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # 减少缓冲区延迟
            
            if not self.cap.isOpened():
                logger.error(f"无法连接到摄像头: {self.camera_id}")
                self.connected = False
                return False
            
            logger.info(f"摄像头连接成功: {self.camera_id}")
            self.connected = True
            return True
        
        except Exception as e:
            logger.error(f"连接摄像头时出错 {self.camera_id}: {str(e)}")
            self.connected = False
            return False
    
    def _start_frame_thread(self):
        """
        启动帧更新线程
        """
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._update_frame, daemon=True)
            self.thread.start()
    
    def _update_frame(self):
        """
        后台线程，持续更新最新的帧
        """
        reconnect_attempts = 0
        consecutive_read_failures = 0
        max_read_failures = 3
        read_timeout = 2.0
        
        while self.running:
            try:
                if not self.connected or self.cap is None or not self.cap.isOpened():
                    if reconnect_attempts < self.max_reconnect_attempts:
                        logger.warning(f"摄像头 {self.camera_id} 连接断开，尝试重新连接 ({reconnect_attempts + 1}/{self.max_reconnect_attempts})")
                        reconnect_attempts += 1
                        time.sleep(self.reconnect_delay)
                        self._connect()
                    else:
                        logger.error(f"摄像头 {self.camera_id} 达到最大重连次数，停止重连")
                        time.sleep(5)
                        reconnect_attempts = 0
                    continue
                
                start_time = time.time()
                ret, frame = self.cap.read()
                read_time = time.time() - start_time
                
                if read_time > read_timeout:
                    logger.warning(f"摄像头 {self.camera_id} 读取帧超时 ({read_time:.2f}秒)")
                    consecutive_read_failures += 1
                    
                    if consecutive_read_failures >= max_read_failures:
                        logger.error(f"摄像头 {self.camera_id} 连续{max_read_failures}次读取超时，尝试重新连接")
                        self.connected = False
                        consecutive_read_failures = 0
                    
                    time.sleep(0.5)
                    continue
                
                if not ret:
                    logger.warning(f"摄像头 {self.camera_id} 无法读取帧")
                    consecutive_read_failures += 1
                    
                    if consecutive_read_failures >= max_read_failures:
                        logger.error(f"摄像头 {self.camera_id} 连续{max_read_failures}次读取失败，尝试重新连接")
                        self.connected = False
                        consecutive_read_failures = 0
                    
                    time.sleep(0.5)
                    continue
                
                consecutive_read_failures = 0
                
                with self.lock:
                    self.last_frame = frame
                    self.last_access_time = time.time()
                    reconnect_attempts = 0
                
                time.sleep(0.01)
            
            except Exception as e:
                logger.error(f"摄像头 {self.camera_id} 更新帧时出错: {str(e)}")
                self.connected = False
                consecutive_read_failures += 1
                time.sleep(1)
    
    def get_frame(self):
        """
        获取最新的帧
        """
        with self.lock:
            self.last_access_time = time.time()
            if self.last_frame is not None:
                return self.last_frame.copy()
            return None
    
    def is_connected(self) -> bool:
        """
        检查摄像头是否已连接
        """
        return self.connected and self.cap is not None and self.cap.isOpened()
    
    def release(self):
        """
        释放资源
        """
        logger.info(f"正在释放摄像头资源: {self.camera_id}")
        self.running = False
        
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)
        
        if self.cap is not None:
            self.cap.release()
        
        logger.info(f"摄像头资源已释放: {self.camera_id}")


class MultiCameraManager:
    """
    多摄像头管理器，支持连接池和并发检测
    """
    
    def __init__(self):
        self.cameras: Dict[str, CameraInstance] = {}
        self.lock = threading.Lock()
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.cleanup_interval = 300  # 5分钟清理一次不活跃的连接
        self.max_idle_time = 600  # 10分钟不活跃则释放连接
        
        # 启动清理线程
        self.cleanup_thread = threading.Thread(target=self._cleanup_inactive_cameras, daemon=True)
        self.cleanup_thread.start()
    
    def _cleanup_inactive_cameras(self):
        """
        清理不活跃的摄像头连接
        """
        while True:
            try:
                current_time = time.time()
                cameras_to_remove = []
                
                with self.lock:
                    for camera_id, camera in self.cameras.items():
                        if current_time - camera.last_access_time > self.max_idle_time:
                            cameras_to_remove.append(camera_id)
                
                for camera_id in cameras_to_remove:
                    logger.info(f"清理不活跃的摄像头连接: {camera_id}")
                    self.remove_camera(camera_id)
                
                time.sleep(self.cleanup_interval)
            
            except Exception as e:
                logger.error(f"清理摄像头连接时出错: {str(e)}")
                time.sleep(60)
    
    def add_camera(self, rtsp_url: str, camera_id: str = None) -> str:
        """
        添加摄像头到连接池
        
        Args:
            rtsp_url: RTSP URL
            camera_id: 摄像头ID，如果不提供则使用URL作为ID
        
        Returns:
            str: 摄像头ID
        """
        if camera_id is None:
            camera_id = rtsp_url
        
        with self.lock:
            if camera_id not in self.cameras:
                logger.info(f"添加新摄像头到连接池: {camera_id}")
                self.cameras[camera_id] = CameraInstance(rtsp_url, camera_id)
            else:
                # 更新访问时间
                self.cameras[camera_id].last_access_time = time.time()
        
        return camera_id
    
    def remove_camera(self, camera_id: str):
        """
        从连接池中移除摄像头
        """
        with self.lock:
            if camera_id in self.cameras:
                camera = self.cameras.pop(camera_id)
                camera.release()
                logger.info(f"从连接池中移除摄像头: {camera_id}")
    
    def get_frame(self, rtsp_url: str, camera_id: str = None):
        """
        获取指定摄像头的帧
        
        Args:
            rtsp_url: RTSP URL
            camera_id: 摄像头ID
        
        Returns:
            numpy.ndarray: 图像帧
        """
        if camera_id is None:
            camera_id = rtsp_url
        
        # 确保摄像头在连接池中
        self.add_camera(rtsp_url, camera_id)
        
        with self.lock:
            if camera_id in self.cameras:
                return self.cameras[camera_id].get_frame()
        
        return None
    
    def get_multiple_frames(self, camera_configs: List[Dict[str, str]]) -> Dict[str, any]:
        """
        并发获取多个摄像头的帧
        
        Args:
            camera_configs: 摄像头配置列表，格式: [{'rtsp_url': 'xxx', 'camera_id': 'xxx'}]
        
        Returns:
            Dict: {camera_id: frame} 或 {camera_id: None}
        """
        results = {}
        
        # 确保所有摄像头都在连接池中
        for config in camera_configs:
            rtsp_url = config['rtsp_url']
            camera_id = config.get('camera_id', rtsp_url)
            self.add_camera(rtsp_url, camera_id)
        
        # 并发获取帧
        def get_single_frame(config):
            rtsp_url = config['rtsp_url']
            camera_id = config.get('camera_id', rtsp_url)
            frame = self.get_frame(rtsp_url, camera_id)
            return camera_id, frame
        
        # 使用线程池并发执行
        futures = [self.executor.submit(get_single_frame, config) for config in camera_configs]
        
        for future in futures:
            try:
                camera_id, frame = future.result(timeout=10)  # 10秒超时
                results[camera_id] = frame
            except Exception as e:
                logger.error(f"获取摄像头帧时出错: {str(e)}")
                # 如果无法确定camera_id，使用索引
                results[f"error_{len(results)}"] = None
        
        return results
    
    def get_camera_status(self) -> Dict[str, Dict[str, any]]:
        """
        获取所有摄像头的状态
        
        Returns:
            Dict: 摄像头状态信息
        """
        status = {}
        
        with self.lock:
            for camera_id, camera in self.cameras.items():
                status[camera_id] = {
                    'connected': camera.is_connected(),
                    'rtsp_url': camera.rtsp_url,
                    'last_access_time': camera.last_access_time,
                    'idle_time': time.time() - camera.last_access_time
                }
        
        return status
    
    def release_all(self):
        """
        释放所有摄像头资源
        """
        logger.info("正在释放所有摄像头资源")
        
        with self.lock:
            for camera in self.cameras.values():
                camera.release()
            self.cameras.clear()
        
        self.executor.shutdown(wait=True)
        logger.info("所有摄像头资源已释放")


# 全局实例
_camera_manager_instance = None
_multi_camera_manager_instance = None


def get_camera_manager() -> CameraManager:
    """
    获取摄像头管理器单例实例（向后兼容）
    
    Returns:
        CameraManager: 摄像头管理器实例
    """
    global _camera_manager_instance
    
    if _camera_manager_instance is None:
        _camera_manager_instance = CameraManager()
    
    return _camera_manager_instance


def get_multi_camera_manager() -> MultiCameraManager:
    """
    获取多摄像头管理器单例实例
    
    Returns:
        MultiCameraManager: 多摄像头管理器实例
    """
    global _multi_camera_manager_instance
    
    if _multi_camera_manager_instance is None:
        _multi_camera_manager_instance = MultiCameraManager()
    
    return _multi_camera_manager_instance