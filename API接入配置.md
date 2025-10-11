## API接入配置

**服务器地址**: http://10.116.5.107:5300
**API密钥**: jingyingnengyuanjiance

### 请求示例

检测接口：
GET http://10.116.5.107:5300/api/detect
Headers: X-API-Key: jingyingnengyuanjiance
或者
headers = {
    'X-API-Key': 'jingyingnengyuanjiance',
    'Content-Type': 'application/json'
}

系统状态：
GET http://10.116.5.107:5300/api/system/status
Headers: X-API-Key: jingyingnengyuanjiance
或者
headers = {
    'X-API-Key': 'jingyingnengyuanjiance',
    'Content-Type': 'application/json'
}