import os
import logging
import numpy as np
from typing import Tuple, Optional, List
from pathlib import Path
from dotenv import load_dotenv

# 尝试导入YOLO
try:
    from ultralytics import YOLO
except ImportError:
    logging.error("无法导入ultralytics库，请确保已安装: pip install ultralytics")
    raise

# 加载环境变量
load_dotenv()

# 获取日志记录器
logger = logging.getLogger(__name__)

# 单例检测器实例
_detector_instance = None

class PersonDetector:
    """
    人体检测器类，使用YOLOv11n模型进行人体检测
    """
    
    def __init__(self):
        """
        初始化人体检测器
        """
        # 加载配置
        self.model_path = os.getenv("MODEL_PATH", "models/yolo11n.pt")
        self.confidence_threshold = float(os.getenv("CONFIDENCE_THRESHOLD", 0.5))
        self.person_class_id = int(os.getenv("PERSON_CLASS_ID", 0))  # COCO数据集中人类的类别ID为0
        
        # 确保模型文件存在
        if not Path(self.model_path).exists():
            logger.error(f"模型文件不存在: {self.model_path}")
            raise FileNotFoundError(f"模型文件不存在: {self.model_path}")
        
        # 加载模型
        logger.info(f"正在加载YOLOv11n模型: {self.model_path}")
        try:
            self.model = YOLO(self.model_path)
            logger.info("YOLOv11n模型加载成功")
        except Exception as e:
            logger.error(f"加载YOLOv11n模型失败: {str(e)}")
            raise
    
    def detect_person(self, frame: np.ndarray) -> Tuple[bool, float]:
        """
        检测图像中是否有人
        
        Args:
            frame: 输入图像帧（numpy数组）
            
        Returns:
            Tuple[bool, float]: (是否有人, 置信度)
        """
        if frame is None or frame.size == 0:
            logger.warning("输入图像为空")
            return False, 0.0
        
        try:
            # 执行检测
            results = self.model(frame, verbose=False)
            
            # 提取检测结果
            if len(results) > 0:
                result = results[0]
                boxes = result.boxes
                
                # 检查是否检测到人
                max_confidence = 0.0
                has_person = False
                
                for box in boxes:
                    # 获取类别ID和置信度
                    cls_id = int(box.cls.item())
                    confidence = float(box.conf.item())
                    
                    # 检查是否为人类且置信度高于阈值
                    if cls_id == self.person_class_id and confidence > self.confidence_threshold:
                        has_person = True
                        if confidence > max_confidence:
                            max_confidence = confidence
                
                return has_person, max_confidence
            
            return False, 0.0
        
        except Exception as e:
            logger.error(f"执行检测时出错: {str(e)}")
            return False, 0.0
    
    def release(self):
        """
        释放资源
        """
        # YOLOv11n模型不需要显式释放资源
        logger.info("人体检测器资源已释放")

def get_detector() -> PersonDetector:
    """
    获取人体检测器单例实例
    
    Returns:
        PersonDetector: 人体检测器实例
    """
    global _detector_instance
    
    if _detector_instance is None:
        _detector_instance = PersonDetector()
    
    return _detector_instance