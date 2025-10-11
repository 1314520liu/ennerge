import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

# 设置测试环境变量
os.environ["API_KEY"] = "test_api_key"
os.environ["MODEL_PATH"] = "models/yolo11n.pt"
os.environ["DEFAULT_RTSP_URL"] = "rtsp://test.url/stream"

# 导入应用
from app.main import app

class TestAPI(unittest.TestCase):
    """
    API测试类
    """
    
    def setUp(self):
        """
        测试前准备
        """
        self.client = TestClient(app)
        self.headers = {"X-API-Key": "test_api_key"}
    
    def test_root_endpoint(self):
        """
        测试根端点
        """
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["message"], "教室人体检测系统API")
        self.assertEqual(data["status"], "running")
    
    def test_health_check(self):
        """
        测试健康检查端点
        """
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "healthy")
    
    @patch('app.core.detector.get_detector')
    @patch('app.core.camera.get_camera_manager')
    def test_detect_endpoint(self, mock_camera_manager, mock_detector):
        """
        测试检测端点
        """
        # 配置模拟对象
        mock_camera = MagicMock()
        mock_camera.get_frame.return_value = MagicMock()  # 模拟帧
        mock_camera_manager.return_value = mock_camera
        
        mock_detector_instance = MagicMock()
        mock_detector_instance.detect_person.return_value = (True, 0.95)  # 模拟检测结果
        mock_detector.return_value = mock_detector_instance
        
        # 发送请求
        response = self.client.get("/api/detect", headers=self.headers)
        
        # 验证结果
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], 1)  # 1表示有人
        self.assertEqual(data["confidence"], 0.95)
        self.assertIn("timestamp", data)
    
    @patch('app.core.camera.get_camera_manager')
    def test_update_camera_config(self, mock_camera_manager):
        """
        测试更新摄像头配置端点
        """
        # 配置模拟对象
        mock_camera = MagicMock()
        mock_camera.update_rtsp_url.return_value = True
        mock_camera_manager.return_value = mock_camera
        
        # 发送请求
        response = self.client.post(
            "/api/camera/config",
            headers=self.headers,
            json={"rtsp_url": "rtsp://new.test.url/stream"}
        )
        
        # 验证结果
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["message"], "摄像头配置已更新")
    
    @patch('app.core.camera.get_camera_manager')
    def test_system_status(self, mock_camera_manager):
        """
        测试系统状态端点
        """
        # 配置模拟对象
        mock_camera = MagicMock()
        mock_camera.is_connected.return_value = True
        mock_camera_manager.return_value = mock_camera
        
        # 发送请求
        response = self.client.get("/api/system/status", headers=self.headers)
        
        # 验证结果
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "running")
        self.assertEqual(data["camera_status"], "connected")
        self.assertIn("uptime", data)
        self.assertIn("last_detection_time", data)

if __name__ == "__main__":
    unittest.main()