# API 测试工具使用指南

本项目提供了两种API测试工具，方便您测试教室人体检测系统的各个接口。

## 🌐 网页版测试工具

### 1. 基础版本 - `api_tester.html`
- **功能**: 基本的API接口测试
- **特点**: 简单易用，包含所有核心接口
- **使用方法**: 直接在浏览器中打开文件

### 2. 增强版本 - `api_test_enhanced.html`
- **功能**: 完整的API测试套件
- **特点**: 
  - 📊 请求历史记录
  - ⏱️ 响应时间显示
  - 🔄 批量测试功能
  - 🎨 更美观的界面
  - 📱 响应式设计
- **使用方法**: 直接在浏览器中打开文件

## 🐍 Python命令行测试工具

### `test_api_simple.py`

功能强大的命令行测试脚本，支持多种使用模式。

#### 安装依赖
```bash
pip install requests
```

#### 使用方法

##### 1. 交互模式（推荐）
```bash
python test_api_simple.py
```
或
```bash
python test_api_simple.py interactive
```

交互模式提供菜单选择：
- 运行所有测试
- 单独测试各个接口
- 连续检测模式
- 修改配置

##### 2. 快速测试所有接口
```bash
python test_api_simple.py test
```

##### 3. 连续检测模式
```bash
python test_api_simple.py detect
# 或指定检测间隔（秒）
python test_api_simple.py detect 10
```

##### 4. 单独测试接口
```bash
# 测试系统状态
python test_api_simple.py status

# 测试摄像头配置
python test_api_simple.py camera
```

#### 配置说明

脚本默认配置：
- **服务器地址**: `http://localhost:5300`
- **API Key**: `jingyingnengyuanjiance`

可以通过交互模式修改配置，或直接编辑脚本文件。

## 🚀 快速开始

### 1. 启动服务器
```bash
# 方式1: 直接运行
python run.py

# 方式2: 使用Docker
docker-compose up
```

### 2. 选择测试工具

**网页测试（推荐新手）**:
- 打开 `api_test_enhanced.html`
- 确认服务器地址为 `http://localhost:5300`
- 点击各个测试按钮

**命令行测试（推荐开发者）**:
```bash
python test_api_simple.py
```

## 📋 测试接口说明

### 1. 系统状态 - `/api/system/status`
- **方法**: GET
- **功能**: 检查系统运行状态
- **返回**: 系统信息和状态

### 2. 人体检测 - `/api/detect`
- **方法**: GET
- **功能**: 执行人体检测
- **返回**: 检测结果和人数统计

### 3. 摄像头配置 - `/api/camera/config`
- **方法**: POST
- **功能**: 更新摄像头RTSP配置
- **参数**: `{"rtsp_url": "rtsp://..."}`

## 🔧 故障排除

### 常见问题

1. **连接失败**
   - 确认服务器已启动
   - 检查端口号是否为5300
   - 确认防火墙设置

2. **API Key错误**
   - 检查API Key是否正确
   - 默认值：`jingyingnengyuanjiance`

3. **CORS错误（网页版）**
   - 使用本地服务器打开HTML文件
   - 或在浏览器中禁用CORS检查

### 调试技巧

1. **查看详细错误**
   - Python脚本会显示详细的错误信息
   - 网页版可以打开浏览器开发者工具查看

2. **测试连接**
   - 先运行系统状态测试
   - 确认基础连接正常后再测试其他接口

3. **日志查看**
   - 查看服务器日志了解详细错误信息
   - 使用 `docker-compose logs` 查看Docker日志

## 📝 自定义测试

### 修改Python脚本

可以根据需要修改 `test_api_simple.py`：
- 添加新的测试接口
- 修改默认配置
- 增加测试数据

### 修改网页工具

可以编辑HTML文件：
- 添加新的API接口
- 修改界面样式
- 增加功能模块

## 🎯 最佳实践

1. **开发阶段**: 使用Python脚本进行自动化测试
2. **演示阶段**: 使用网页工具进行可视化展示
3. **监控阶段**: 使用连续检测模式监控系统状态
4. **调试阶段**: 结合服务器日志和测试工具定位问题

---

💡 **提示**: 建议先使用网页版工具熟悉接口，然后使用Python脚本进行深入测试。