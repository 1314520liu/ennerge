import os
import sys
import unittest
import numpy as np
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.detector import PersonDetector

class TestPersonDetector(unittest.TestCase):
    """
    人体检测器测试类
    """
    
    def setUp(self):
        """
        测试前准备
        """
        # 设置测试环境变量
        os.environ["MODEL_PATH"] = "models/yolo11n.pt"
        os.environ["CONFIDENCE_THRESHOLD"] = "0.5"
        os.environ["PERSON_CLASS_ID"] = "0"
        
        # 跳过实际的模型加载，仅在模型文件存在时运行测试
        model_path = os.environ["MODEL_PATH"]
        if not Path(model_path).exists():
            self.skipTest(f"模型文件不存在: {model_path}")
    
    def test_detector_initialization(self):
        """
        测试检测器初始化
        """
        try:
            detector = PersonDetector()
            self.assertIsNotNone(detector)
            self.assertIsNotNone(detector.model)
        except Exception as e:
            self.fail(f"检测器初始化失败: {str(e)}")
    
    def test_empty_frame_detection(self):
        """
        测试空帧检测
        """
        try:
            detector = PersonDetector()
            has_person, confidence = detector.detect_person(None)
            self.assertFalse(has_person)
            self.assertEqual(confidence, 0.0)
        except Exception as e:
            self.fail(f"空帧检测测试失败: {str(e)}")
    
    def test_detect_person_with_empty_image(self):
        """
        测试使用空图像进行检测
        """
        try:
            detector = PersonDetector()
            empty_image = np.array([])
            has_person, confidence = detector.detect_person(empty_image)
            self.assertFalse(has_person)
            self.assertEqual(confidence, 0.0)
        except Exception as e:
            self.fail(f"空图像检测测试失败: {str(e)}")

if __name__ == "__main__":
    unittest.main()