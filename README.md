# 教室人体检测系统需求文档

## 1. 项目概述

### 1.1 项目背景
本项目旨在开发一个基于计算机视觉的教室人体检测系统，通过摄像头实时监测教室内是否有人，以便自动控制教室内的能源设备（如空调、照明等），达到节能减排的目的。

### 1.2 项目目标
- 开发一个高精度的人体检测系统，能够准确识别教室内是否有人
- 提供API接口，便于与教室能源管理系统集成
- 支持多种摄像头接入方式，默认支持RTSP协议
- 系统部署简单，维护成本低
- 检测结果准确可靠，误报率低

## 2. 功能需求

### 2.1 核心功能
- **人体检测**：使用先进的计算机视觉模型，检测教室内是否有人
- **结果输出**：检测到有人时返回1，无人时返回0
- **摄像头管理**：支持通过API更改摄像头链接
- **多摄像头支持**：支持同时检测多个摄像头，批量返回检测结果
- **实时监测**：系统能够实时处理摄像头视频流

### 2.2 接口需求
- **单摄像头检测接口**：提供HTTP API，返回单个教室人员状态
- **批量检测接口**：提供HTTP API，同时检测多个摄像头并返回结果
- **摄像头配置接口**：提供HTTP API，允许更改摄像头链接
- **系统状态接口**：提供HTTP API，查询系统运行状态

## 3. 技术方案

### 3.1 系统架构

本系统采用分层架构设计，确保代码的可维护性、可扩展性和可测试性：

#### 3.1.1 架构层次
```
┌─────────────────────────────────────────┐
│              API Controllers            │  ← HTTP请求处理层
├─────────────────────────────────────────┤
│               Services                  │  ← 业务逻辑层
├─────────────────────────────────────────┤
│              Repositories               │  ← 数据访问层
├─────────────────────────────────────────┤
│               Domain                    │  ← 领域实体层
└─────────────────────────────────────────┘
```

#### 3.1.2 核心组件
- **API Controllers**：处理HTTP请求，参数验证，响应格式化
- **Services**：实现业务逻辑，协调各种操作
- **Repositories**：数据访问抽象，支持内存存储和未来数据库扩展
- **Domain Entities**：核心业务实体定义
- **DTOs**：数据传输对象，定义API输入输出格式
- **Configuration**：统一配置管理，支持环境变量
- **Dependency Injection**：依赖注入系统，便于测试和维护

#### 3.1.3 目录结构
```
app/
├── api/                    # API层
│   ├── controllers/        # 控制器
│   └── dependencies.py     # 依赖注入
├── services/              # 业务逻辑层
├── repositories/          # 数据访问层
├── domain/               # 领域模型
├── dto/                  # 数据传输对象
├── config/               # 配置管理
└── main.py              # 应用入口
```

### 3.2 技术选型
- **编程语言**：Python 3.8+
- **Web框架**：FastAPI
- **计算机视觉库**：OpenCV, Ultralytics YOLOv11n
- **配置管理**：Pydantic Settings
- **依赖注入**：FastAPI Depends
- **部署**：Docker容器化部署

### 3.3 架构设计原则

#### 3.3.1 设计原则
- **单一职责原则**：每个类和模块只负责一个功能
- **依赖倒置原则**：高层模块不依赖低层模块，都依赖抽象
- **开闭原则**：对扩展开放，对修改关闭
- **接口隔离原则**：使用多个专门的接口，而不是单一的总接口

#### 3.3.2 架构优势
- **可维护性**：清晰的分层结构，便于代码维护和调试
- **可测试性**：依赖注入和接口抽象，便于单元测试和集成测试
- **可扩展性**：模块化设计，便于添加新功能和替换组件
- **可重用性**：业务逻辑与框架解耦，便于代码复用
- **配置管理**：统一的配置系统，支持环境变量和类型验证

### 3.4 摄像头接入
- 默认支持RTSP协议摄像头
- 默认摄像头链接：`rtsp://10.112.7.81:554/live/ch4_1`
- 支持通过API动态更改摄像头链接
- 支持GStreamer管道处理RTSP流，提高连接稳定性和性能
- 可通过环境变量配置GStreamer参数，优化视频流处理

## 4. 非功能需求

### 4.1 性能需求
- 检测延迟：<1秒
- 支持同时处理多个摄像头视频流
- CPU占用率：<50%（标准服务器配置下）

### 4.2 可靠性需求
- 系统7*24小时稳定运行
- 摄像头断开自动重连
- 检测准确率>95%
- 误报率<5%

### 4.3 安全需求
- API访问权限控制
- 数据传输加密（可选）

## 5. 系统接口定义

### 5.1 单摄像头检测接口（兼容接口）
```
GET /api/detect?api_key=your-api-key
```
响应：
```json
{
  "status": 1,  // 0表示无人，1表示有人
  "confidence": 0.85,  // 置信度
  "timestamp": "2023-06-01T12:00:00Z"
}
```

### 5.2 批量多摄像头检测接口（新功能）
```
POST /api/detect/batch
Content-Type: application/json
X-API-Key: your-api-key
```
请求体：
```json
{
  "cameras": [
    {
      "rtsp_url": "rtsp://192.168.1.100:554/stream1",
      "camera_id": "classroom_001",
      "name": "教室A摄像头",
      "location": "一楼教室A"
    },
    {
      "rtsp_url": "rtsp://192.168.1.101:554/stream1",
      "camera_id": "classroom_002",
      "name": "教室B摄像头",
      "location": "二楼教室B"
    }
  ],
  "options": {
    "timeout": 10,
    "parallel": true,
    "fail_fast": false
  }
}
```
响应：
```json
{
  "results": [
    {
      "camera_id": "classroom_001",
      "rtsp_url": "rtsp://192.168.1.100:554/stream1",
      "status": 1,
      "confidence": 0.92,
      "timestamp": "2023-06-01T12:00:00Z",
      "error": null,
      "name": "教室A摄像头",
      "location": "一楼教室A"
    },
    {
      "camera_id": "classroom_002",
      "rtsp_url": "rtsp://192.168.1.101:554/stream1",
      "status": 0,
      "confidence": 0.88,
      "timestamp": "2023-06-01T12:00:00Z",
      "error": null,
      "name": "教室B摄像头",
      "location": "二楼教室B"
    }
  ],
  "total_cameras": 2,
  "successful_detections": 2,
  "failed_detections": 0,
  "detection_timestamp": "2023-06-01T12:00:00Z"
}
```

### 5.3 摄像头配置接口
```
POST /api/camera/config
```
请求体：
```json
{
  "rtsp_url": "rtsp://example.com/live/stream1"
}
```
响应：
```json
{
  "success": true,
  "message": "Camera configuration updated"
}
```

### 5.4 系统状态接口
```
GET /api/system/status
```
响应：
```json
{
  "status": "running",
  "uptime": 86400,  // 秒
  "camera_status": "connected",
  "last_detection_time": "2023-06-01T12:00:00Z"
}
```

## 6. 部署方案

### 6.1 环境要求
- 操作系统：Linux (推荐Ubuntu 20.04+)
- CPU：4核+
- 内存：8GB+
- 存储：20GB+
- GPU：推荐NVIDIA GPU (用于加速模型推理)
- 系统依赖：GStreamer及其插件（用于优化RTSP流处理）

### 6.2 部署步骤
1. 安装Docker和Docker Compose
2. 克隆代码仓库
3. 配置环境变量（包括RTSP URL和GStreamer参数）
   - 复制`.env.example`为`.env`并根据需要修改
   - 可调整GStreamer参数以优化视频流处理：
     - `GST_LATENCY`：延迟设置（默认0）
     - `GST_DROP_ON_LATENCY`：是否在延迟时丢弃帧（默认true）
     - `GST_TCP_TIMEOUT`：TCP超时时间（默认5000000微秒）
     - `GST_RETRY`：重试次数（默认3）
4. 构建并启动Docker容器
   ```bash
   # 使用Docker Compose部署
   docker-compose up --build -d
   
   # 或手动Docker部署
   docker build -t ennerge-detector .
   docker run -d --name ennerge-detector -p 5300:5300 ennerge-detector
   ```
5. 验证系统功能
   ```bash
   # 检查系统状态
   curl http://localhost:5300/api/system/status
   
   # 测试单摄像头检测（需要API密钥）
   curl "http://localhost:5300/api/detect?api_key=your-api-key"
   
   # 测试批量检测
   curl -X POST "http://localhost:5300/api/detect/batch" \
     -H "Content-Type: application/json" \
     -H "X-API-Key: your-api-key" \
     -d '{"cameras":[{"rtsp_url":"rtsp://example.com/stream"}]}'
   ```

## 7. 测试方案

### 7.1 单元测试
- API接口测试
- 检测模型准确性测试

### 7.2 集成测试
- 与摄像头的连接测试
- 系统长时间运行稳定性测试

### 7.3 性能测试
- 系统资源占用测试
- 并发请求处理能力测试

## 8. 维护计划

### 8.1 日常维护
- 日志监控
- 系统资源监控
- 定期检查摄像头连接状态

### 8.2 故障处理
- 摄像头连接失败自动重试
- 系统异常自动重启
- 关键错误邮件通知

## 9. 项目时间线

- 需求分析与设计：1周
- 核心功能开发：2周
- 系统测试与优化：1周
- 部署与文档完善：1周

## 10. 风险评估

- 摄像头稳定性风险：摄像头可能因网络问题断开连接
  - 缓解措施：使用GStreamer管道处理RTSP流，设置适当的超时参数，实现自动重连机制
- 检测准确性风险：特殊光照条件下可能影响检测准确性
- 系统性能风险：高并发请求可能导致系统响应延迟

## 11. 开发指南

### 11.1 项目结构
详细的架构设计请参考 [ARCHITECTURE.md](./ARCHITECTURE.md) 文档。

### 11.2 开发环境设置
```bash
# 1. 克隆项目
git clone <repository-url>
cd ennerge

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置必要的配置

# 5. 运行开发服务器
python app/main.py
```

### 11.3 代码规范
- 遵循PEP 8代码风格
- 使用类型注解
- 编写单元测试
- 添加适当的文档字符串

### 11.4 测试
```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_services.py

# 运行测试并生成覆盖率报告
pytest --cov=app tests/
```

## 12. 功能特性

### 12.1 已实现功能
- ✅ 分层架构设计（Controllers/Services/Repositories/Domain）
- ✅ 依赖注入系统
- ✅ 统一配置管理
- ✅ 支持多教室多摄像头并行检测（批量检测接口）
- ✅ 混合模式API设计（兼容单摄像头 + 支持多摄像头）
- ✅ 摄像头连接池管理和资源优化
- ✅ API密钥认证和安全保护
- ✅ 详细的检测结果和错误处理
- ✅ 完整的API文档和使用示例
- ✅ 完整的测试套件

### 12.2 未来扩展
- 添加人数统计功能
- 集成教室预约系统
- 开发移动端应用
- 添加异常行为检测功能
- 支持更多摄像头协议（HTTP、WebRTC等）
- 添加检测结果历史记录和分析
- 数据库持久化支持
- 分布式部署支持