# 开发者指南

## 快速开始

### 1. 环境准备
```bash
# Python 3.8+ 环境
python --version

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置设置
```bash
# 复制环境配置文件
cp .env.example .env

# 编辑配置文件
# 设置API密钥、RTSP URL等
```

### 3. 运行应用
```bash
# 开发模式运行
python app/main.py

# 或使用uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 5300
```

## 架构概览

### 分层结构
```
API Controllers  ← HTTP请求处理
     ↓
Services        ← 业务逻辑
     ↓
Repositories    ← 数据访问
     ↓
Domain          ← 核心实体
```

### 核心组件

#### 1. Controllers (app/api/controllers/)
- `detection_controller.py` - 检测相关API
- `camera_controller.py` - 摄像头管理API
- `system_controller.py` - 系统状态API
- `logs_controller.py` - 日志管理API

#### 2. Services (app/services/)
- `detection_service.py` - 检测业务逻辑
- `camera_service.py` - 摄像头业务逻辑
- `system_service.py` - 系统业务逻辑

#### 3. Repositories (app/repositories/)
- `memory_repositories.py` - 内存存储实现
- `interfaces.py` - 存储接口定义

#### 4. Domain (app/domain/)
- `entities.py` - 核心业务实体

## 开发工作流

### 1. 添加新功能
1. 在 `domain/entities.py` 中定义实体
2. 在 `repositories/interfaces.py` 中定义接口
3. 在 `repositories/memory_repositories.py` 中实现存储
4. 在 `services/` 中实现业务逻辑
5. 在 `api/controllers/` 中实现API端点
6. 在 `dto/` 中定义请求/响应模型
7. 编写测试

### 2. 修改现有功能
1. 确定修改的层次
2. 从底层（Domain/Repository）开始修改
3. 逐层向上更新（Service → Controller）
4. 更新相关测试

### 3. 配置管理
- 所有配置在 `app/config/settings.py` 中定义
- 使用环境变量覆盖默认值
- 支持类型验证和字段别名

## 测试指南

### 运行测试
```bash
# 运行所有测试
pytest

# 运行特定层的测试
pytest tests/test_controllers.py
pytest tests/test_services.py
pytest tests/test_repositories.py

# 生成覆盖率报告
pytest --cov=app tests/
```

### 测试结构
- `test_controllers.py` - API端点测试
- `test_services.py` - 业务逻辑测试
- `test_repositories.py` - 数据访问测试
- `test_api.py` - 集成测试

## 代码规范

### 1. 命名约定
- 类名：PascalCase (`DetectionService`)
- 函数/变量：snake_case (`get_detection_result`)
- 常量：UPPER_SNAKE_CASE (`DEFAULT_TIMEOUT`)

### 2. 类型注解
```python
from typing import List, Optional, Dict, Any

def process_detection(
    camera_id: str,
    confidence_threshold: float = 0.5
) -> Optional[DetectionResult]:
    pass
```

### 3. 文档字符串
```python
def detect_person(self, image: np.ndarray) -> DetectionResult:
    """
    检测图像中的人体
    
    Args:
        image: 输入图像数组
        
    Returns:
        DetectionResult: 检测结果
        
    Raises:
        DetectionError: 检测失败时抛出
    """
    pass
```

## 依赖注入

### 使用方式
```python
from app.api.dependencies import get_detection_service

@router.post("/detect")
async def detect(
    request: DetectionRequest,
    service: DetectionService = Depends(get_detection_service)
):
    return await service.detect_single_camera(request.camera_id)
```

### 添加新依赖
1. 在 `app/api/dependencies.py` 中定义提供者函数
2. 使用 `@lru_cache()` 装饰器确保单例
3. 在控制器中使用 `Depends()` 注入

## 常见问题

### 1. 添加新的存储后端
1. 实现 `repositories/interfaces.py` 中的接口
2. 在 `dependencies.py` 中注册新的实现
3. 更新配置以选择存储后端

### 2. 修改API响应格式
1. 更新 `dto/responses.py` 中的模型
2. 确保控制器返回正确的格式
3. 更新相关测试

### 3. 添加新的配置项
1. 在 `config/settings.py` 中添加字段
2. 设置默认值和环境变量名
3. 在需要的地方注入配置

## 部署注意事项

### 1. 环境变量
确保生产环境设置了必要的环境变量：
- `API_KEY` - API访问密钥
- `RTSP_URL` - 默认摄像头URL
- `LOG_LEVEL` - 日志级别

### 2. 性能优化
- 使用适当的工作进程数
- 配置合适的超时时间
- 监控内存使用情况

### 3. 安全考虑
- 使用强API密钥
- 启用HTTPS
- 限制CORS来源