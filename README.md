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
- **前端**：简洁的Web管理界面（可选）
- **后端**：Python Flask/FastAPI服务
- **检测引擎**：基于YOLOv11n或其他先进的目标检测模型
- **视频处理**：OpenCV处理RTSP视频流

### 3.2 技术选型
- **编程语言**：Python 3.8+
- **Web框架**：FastAPI
- **计算机视觉库**：OpenCV, Ultralytics YOLOv11n
- **部署**：Docker容器化部署

### 3.3 摄像头接入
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

## 11. 功能特性

### 11.1 已实现功能
- ✅ 支持多教室多摄像头并行检测（批量检测接口）
- ✅ 混合模式API设计（兼容单摄像头 + 支持多摄像头）
- ✅ 摄像头连接池管理和资源优化
- ✅ API密钥认证和安全保护
- ✅ 详细的检测结果和错误处理
- ✅ 完整的API文档和使用示例

### 11.2 未来扩展
- 添加人数统计功能
- 集成教室预约系统
- 开发移动端应用
- 添加异常行为检测功能
- 支持更多摄像头协议（HTTP、WebRTC等）
- 添加检测结果历史记录和分析