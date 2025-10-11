import os
import sys
import unittest
import time
from pathlib import Path
from unittest.mock import patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.camera import CameraManager

class TestCameraManager(unittest.TestCase):
    """
    摄像头管理器测试类
    """
    
    def setUp(self):
        """
        测试前准备
        """
        # 设置测试环境变量
        os.environ["DEFAULT_RTSP_URL"] = "rtsp://test.url/stream"
        os.environ["MAX_RECONNECT_ATTEMPTS"] = "3"
        os.environ["RECONNECT_DELAY"] = "1"
    
    @patch('cv2.VideoCapture')
    def test_camera_initialization(self, mock_video_capture):
        """
        测试摄像头管理器初始化
        """
        # 配置模拟对象
        mock_instance = MagicMock()
        mock_instance.isOpened.return_value = True
        mock_video_capture.return_value = mock_instance
        
        # 创建摄像头管理器
        camera_manager = CameraManager()
        
        # 验证结果
        self.assertTrue(camera_manager.is_connected())
        self.assertEqual(camera_manager.rtsp_url, "rtsp://test.url/stream")
        
        # 清理
        camera_manager.release()
    
    @patch('cv2.VideoCapture')
    def test_update_rtsp_url(self, mock_video_capture):
        """
        测试更新RTSP URL
        """
        # 配置模拟对象
        mock_instance = MagicMock()
        mock_instance.isOpened.return_value = True
        mock_video_capture.return_value = mock_instance
        
        # 创建摄像头管理器
        camera_manager = CameraManager()
        
        # 更新URL
        new_url = "rtsp://new.test.url/stream"
        result = camera_manager.update_rtsp_url(new_url)
        
        # 验证结果
        self.assertTrue(result)
        self.assertEqual(camera_manager.rtsp_url, new_url)
        
        # 清理
        camera_manager.release()
    
    @patch('cv2.VideoCapture')
    def test_connection_failure(self, mock_video_capture):
        """
        测试连接失败
        """
        # 配置模拟对象
        mock_instance = MagicMock()
        mock_instance.isOpened.return_value = False
        mock_video_capture.return_value = mock_instance
        
        # 创建摄像头管理器
        camera_manager = CameraManager()
        
        # 验证结果
        self.assertFalse(camera_manager.is_connected())
        
        # 清理
        camera_manager.release()

if __name__ == "__main__":
    unittest.main()