# 多摄像头检测API对接文档

## 概述

本文档描述了多摄像头人员检测系统的API接口，支持单摄像头和批量多摄像头检测功能。

## 基础信息

- **基础URL**: `http://your-server:5300/api`
- **认证方式**: API密钥认证
- **内容类型**: `application/json`
- **API密钥**: 在请求头中添加 `X-API-Key` 或作为查询参数 `api_key`

## API接口

###  批量多摄像头检测 (新接口)

**接口地址**: `POST /api/detect/batch`

**描述**: 同时检测多个摄像头中是否有人，支持并发处理。

**请求头**:
```
Content-Type: application/json
X-API-Key: your-api-key
```

**请求体**:
```json
{
  "cameras": [
    {
      "rtsp_url": "rtsp://192.168.1.100:554/stream1",
      "camera_id": "camera_001",
      "name": "大厅摄像头",
      "location": "一楼大厅"
    },
    {
      "rtsp_url": "rtsp://192.168.1.101:554/stream1",
      "camera_id": "camera_002",
      "name": "会议室摄像头",
      "location": "二楼会议室"
    }
  ],
  "options": {
    "timeout": 10,
    "parallel": true,
    "fail_fast": false
  }
}
```

**请求参数说明**:

#### cameras (array, required)
摄像头配置列表，每个摄像头包含：
- `rtsp_url` (string, required): RTSP流地址
- `camera_id` (string, optional): 摄像头唯一标识，默认为 `camera_1`, `camera_2` 等
- `name` (string, optional): 摄像头名称
- `location` (string, optional): 摄像头位置描述

#### options (object, optional)
检测选项：
- `timeout` (integer, default: 10): 单个摄像头连接超时时间（秒）
- `parallel` (boolean, default: true): 是否并行处理多个摄像头
- `fail_fast` (boolean, default: false): 遇到错误时是否立即停止

**响应格式**:
```json
{
  "results": [
    {
      "camera_id": "camera_001",
      "rtsp_url": "rtsp://192.168.1.100:554/stream1",
      "status": 1,
      "confidence": 0.92,
      "timestamp": "2024-01-15T10:30:00.123456",
      "error": null,
      "name": "大厅摄像头",
      "location": "一楼大厅"
    },
    {
      "camera_id": "camera_002",
      "rtsp_url": "rtsp://192.168.1.101:554/stream1",
      "status": null,
      "confidence": null,
      "timestamp": "2024-01-15T10:30:00.123456",
      "error": "连接超时",
      "name": "会议室摄像头",
      "location": "二楼会议室"
    }
  ],
  "total_cameras": 2,
  "successful_detections": 1,
  "failed_detections": 1,
  "detection_timestamp": "2024-01-15T10:30:00.123456"
}
```

**响应参数说明**:

#### results (array)
每个摄像头的检测结果：
- `camera_id` (string): 摄像头标识
- `rtsp_url` (string): RTSP流地址
- `status` (integer|null): 检测状态（0=无人，1=有人，null=检测失败）
- `confidence` (float|null): 检测置信度（0-1之间）
- `timestamp` (string): 检测时间戳
- `error` (string|null): 错误信息（如果有）
- `name` (string|null): 摄像头名称
- `location` (string|null): 摄像头位置

#### 汇总信息
- `total_cameras` (integer): 总摄像头数量
- `successful_detections` (integer): 成功检测的摄像头数量
- `failed_detections` (integer): 检测失败的摄像头数量
- `detection_timestamp` (string): 批量检测开始时间

## 使用示例



### Python 示例

```python
import requests
import json

# API配置
API_BASE_URL = "http://localhost:8080/api"
API_KEY = "your-api-key"

# 单摄像头检测
def single_detection():
    response = requests.get(
        f"{API_BASE_URL}/detect",
        params={"api_key": API_KEY}
    )
    return response.json()

# 批量检测
def batch_detection(cameras):
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY
    }
    
    data = {
        "cameras": cameras,
        "options": {
            "timeout": 10,
            "parallel": True,
            "fail_fast": False
        }
    }
    
    response = requests.post(
        f"{API_BASE_URL}/detect/batch",
        headers=headers,
        json=data
    )
    return response.json()

# 使用示例
if __name__ == "__main__":
    # 单摄像头检测
    result = single_detection()
    print("单摄像头检测结果:", result)
    
    # 批量检测
    cameras = [
        {
            "rtsp_url": "rtsp://192.168.1.100:554/stream1",
            "camera_id": "cam_001",
            "name": "入口摄像头",
            "location": "主入口"
        },
        {
            "rtsp_url": "rtsp://192.168.1.101:554/stream1",
            "camera_id": "cam_002",
            "name": "走廊摄像头",
            "location": "二楼走廊"
        }
    ]
    
    batch_result = batch_detection(cameras)
    print("批量检测结果:", json.dumps(batch_result, indent=2, ensure_ascii=False))
```

### JavaScript 示例

```javascript
// API配置
const API_BASE_URL = 'http://localhost:8080/api';
const API_KEY = 'your-api-key';

// 单摄像头检测
async function singleDetection() {
    try {
        const response = await fetch(`${API_BASE_URL}/detect?api_key=${API_KEY}`);
        const result = await response.json();
        return result;
    } catch (error) {
        console.error('单摄像头检测失败:', error);
        throw error;
    }
}

// 批量检测
async function batchDetection(cameras) {
    try {
        const response = await fetch(`${API_BASE_URL}/detect/batch`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': API_KEY
            },
            body: JSON.stringify({
                cameras: cameras,
                options: {
                    timeout: 10,
                    parallel: true,
                    fail_fast: false
                }
            })
        });
        
        const result = await response.json();
        return result;
    } catch (error) {
        console.error('批量检测失败:', error);
        throw error;
    }
}

// 使用示例
async function main() {
    // 单摄像头检测
    const singleResult = await singleDetection();
    console.log('单摄像头检测结果:', singleResult);
    
    // 批量检测
    const cameras = [
        {
            rtsp_url: 'rtsp://192.168.1.100:554/stream1',
            camera_id: 'entrance_cam',
            name: '入口摄像头',
            location: '主入口'
        },
        {
            rtsp_url: 'rtsp://192.168.1.101:554/stream1',
            camera_id: 'corridor_cam',
            name: '走廊摄像头',
            location: '二楼走廊'
        }
    ];
    
    const batchResult = await batchDetection(cameras);
    console.log('批量检测结果:', batchResult);
}

main().catch(console.error);
```

## 错误处理

### HTTP状态码
- `200`: 成功
- `400`: 请求参数错误
- `401`: API密钥无效
- `403`: 访问被拒绝
- `500`: 服务器内部错误
- `503`: 服务不可用（摄像头连接失败）

### 错误响应格式
```json
{
  "detail": "错误描述信息"
}
```

### 常见错误
1. **API密钥错误**: 检查API密钥是否正确
2. **RTSP连接失败**: 检查摄像头网络连接和RTSP URL
3. **超时错误**: 增加timeout参数值
4. **摄像头数量限制**: 单次批量检测最多支持20个摄像头

## 性能建议

1. **批量检测优势**:
   - 并发处理多个摄像头，提高效率
   - 统一的连接管理和资源优化
   - 减少API调用次数

2. **最佳实践**:
   - 合理设置timeout值（建议10-30秒）
   - 启用parallel选项以提高并发性能
   - 根据网络条件调整摄像头数量
   - 使用有意义的camera_id便于结果匹配

3. **资源管理**:
   - 系统会自动管理摄像头连接池
   - 连接会在检测完成后适当释放
   - 支持连接复用以提高性能

## 安全说明

1. **API密钥管理**:
   - 请妥善保管API密钥
   - 定期更换API密钥
   - 不要在客户端代码中硬编码密钥

2. **网络安全**:
   - 建议使用HTTPS协议
   - 限制API访问的IP地址范围
   - 监控API使用情况

