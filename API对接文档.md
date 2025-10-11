# 教室人体检测系统 API 对接文档

## 1. 概述

本文档提供教室人体检测系统的API接口说明，用于前后端对接。系统基于计算机视觉技术，通过RTSP摄像头实时检测教室是否有人。

## 2. 基本信息

- **基础URL**: `http://<服务器IP>:<端口>/api`
- **默认端口**: 5300
- **认证方式**: API Key (通过请求头 `X-API-Key` 传递)

## 3. 认证

所有API请求都需要通过API Key进行认证。

```
X-API-Key: your_api_key_here
```

> 注意：API Key在服务器的`.env`文件中配置，请确保妥善保管。

## 4. API接口

### 4.1 检测接口

#### 请求

```
GET /api/detect
```

#### 响应

```json
{
  "status": 1,         // 0表示无人，1表示有人
  "confidence": 0.95,  // 检测置信度
  "timestamp": "2023-11-01T12:34:56.789"  // 检测时间
}
```

#### 错误响应

```json
{
  "detail": "无法获取摄像头画面"
}
```

```json
{
  "detail": "检测失败: <错误信息>"
}
```

#### 示例 (Python)

```python
import requests

url = "http://10.116.5.107:5300/api/detect"
headers = {"X-API-Key": "jingyingnengyuanjiance"}

response = requests.get(url, headers=headers)
if response.status_code == 200:
    data = response.json()
    if data["status"] == 1:
        print(f"检测到人，置信度: {data['confidence']}")
    else:
        print("未检测到人")
else:
    print(f"请求失败: {response.text}")
```

### 4.2 摄像头配置接口

#### 请求

```
POST /api/camera/config
```

#### 请求体

```json
{
  "rtsp_url": "rtsp://example.com/live/stream"
}
```

#### 响应

```json
{
  "success": true,
  "message": "摄像头配置已更新"
}
```

#### 错误响应

```json
{
  "success": false,
  "message": "摄像头配置更新失败"
}
```

```json
{
  "detail": "更新摄像头配置失败: <错误信息>"
}
```

#### 示例 (Python)

```python
import requests

url = "http://localhost:5300/api/camera/config"
headers = {"X-API-Key": "your_api_key_here"}
data = {"rtsp_url": "rtsp://new-camera.example.com/stream"}

response = requests.post(url, json=data, headers=headers)
if response.status_code == 200:
    result = response.json()
    print(f"配置更新: {result['success']}, 消息: {result['message']}")
else:
    print(f"请求失败: {response.text}")
```

### 4.3 系统状态接口

#### 请求

```
GET /api/system/status
```

#### 响应

```json
{
  "status": "running",  // 系统状态
  "uptime": 3600,       // 系统运行时间（秒）
  "camera_status": "connected",  // 摄像头连接状态: connected 或 disconnected
  "last_detection_time": "2023-11-01T12:34:56.789"  // 最后一次检测时间
}
```

#### 错误响应

```json
{
  "detail": "获取系统状态失败: <错误信息>"
}
```

#### 示例 (Python)

```python
import requests

url = "http://localhost:5300/api/system/status"
headers = {"X-API-Key": "your_api_key_here"}

response = requests.get(url, headers=headers)
if response.status_code == 200:
    status = response.json()
    print(f"系统状态: {status['status']}")
    print(f"运行时间: {status['uptime']}秒")
    print(f"摄像头状态: {status['camera_status']}")
    print(f"最后检测时间: {status['last_detection_time']}")
else:
    print(f"请求失败: {response.text}")
```

## 5. 常见问题

### 5.1 认证失败

如果收到 401 Unauthorized 错误，请检查：
- API Key 是否正确
- 请求头中的 X-API-Key 是否正确设置

### 5.2 无法获取摄像头画面

如果检测接口返回 "无法获取摄像头画面" 错误，请检查：
- RTSP URL 是否正确
- 摄像头是否在线
- 网络连接是否正常

### 5.3 检测失败

如果检测接口返回 "检测失败" 错误，可能是由于：
- 模型加载失败
- 内存不足
- 图像处理错误

## 6. 环境变量配置

以下是系统关键环境变量的说明，可在 `.env` 文件中配置：

```
# 服务器配置
HOST=0.0.0.0
PORT=5300

# 摄像头配置
DEFAULT_RTSP_URL=rtsp://example.com/live/stream

# 检测配置
DETECTION_INTERVAL=1  # 检测间隔（秒）
CONFIDENCE_THRESHOLD=0.5  # 置信度阈值

# 安全配置
API_KEY=your_api_key_here  # 用于API认证的密钥
```