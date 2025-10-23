# 教室人体检测系统 - 架构设计文档

## 概述

本项目采用分层架构设计，遵循领域驱动设计（DDD）和依赖倒置原则，实现了高内聚、低耦合的系统架构。

## 架构层次

```
┌─────────────────────────────────────────────────────────────┐
│                    API 控制器层 (Controllers)                 │
│                   HTTP 请求处理和响应                        │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                     业务服务层 (Services)                    │
│                   业务逻辑和流程编排                         │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                    数据访问层 (Repositories)                 │
│                   数据持久化和访问抽象                       │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                     领域层 (Domain)                         │
│                   业务实体和领域模型                         │
└─────────────────────────────────────────────────────────────┘
```

## 目录结构

```
app/
├── api/                    # API层
│   ├── controllers/        # 控制器 - HTTP请求处理
│   ├── dependencies.py     # 依赖注入配置
│   └── auth.py            # 认证中间件
├── services/              # 业务服务层
│   ├── detection_service.py    # 检测业务逻辑
│   ├── camera_service.py       # 摄像头管理业务逻辑
│   └── system_service.py       # 系统监控业务逻辑
├── repositories/          # 数据访问层
│   ├── interfaces.py      # 仓库接口定义
│   └── memory_repository.py    # 内存实现
├── domain/               # 领域层
│   └── entities.py       # 业务实体
├── dto/                  # 数据传输对象
│   ├── requests.py       # 请求DTO
│   └── responses.py      # 响应DTO
├── config/               # 配置管理
│   └── settings.py       # 应用配置
├── core/                 # 核心组件
│   ├── detector.py       # 检测器
│   └── camera.py         # 摄像头管理
└── utils/                # 工具类
```

## 各层职责

### 1. API控制器层 (Controllers)

**职责：**
- 处理HTTP请求和响应
- 参数验证和格式转换
- 错误处理和状态码管理
- 调用业务服务层

**特点：**
- 薄层设计，不包含业务逻辑
- 统一的错误处理机制
- RESTful API设计

**主要文件：**
- `detection_controller.py` - 检测相关API
- `camera_controller.py` - 摄像头管理API
- `system_controller.py` - 系统状态API
- `logs_controller.py` - 日志管理API

### 2. 业务服务层 (Services)

**职责：**
- 实现核心业务逻辑
- 协调多个仓库和外部服务
- 事务管理和业务规则验证
- 业务流程编排

**特点：**
- 包含所有业务逻辑
- 依赖仓库接口而非具体实现
- 支持异步操作

**主要服务：**
- `DetectionService` - 人体检测业务逻辑
- `CameraService` - 摄像头管理业务逻辑
- `SystemService` - 系统监控和日志管理

### 3. 数据访问层 (Repositories)

**职责：**
- 数据持久化和检索
- 数据访问抽象
- 查询优化和缓存

**特点：**
- 接口与实现分离
- 支持多种存储后端
- 统一的数据访问模式

**仓库接口：**
- `ICameraRepository` - 摄像头数据访问
- `IDetectionRepository` - 检测结果数据访问
- `ISystemRepository` - 系统状态数据访问
- `ILogRepository` - 日志数据访问
- `IConfigRepository` - 配置数据访问

### 4. 领域层 (Domain)

**职责：**
- 定义业务实体和值对象
- 封装业务规则和约束
- 提供领域服务

**主要实体：**
- `Camera` - 摄像头实体
- `DetectionResult` - 检测结果实体
- `SystemStatus` - 系统状态实体
- `LogEntry` - 日志条目实体

### 5. 数据传输对象 (DTO)

**职责：**
- API请求和响应的数据结构
- 数据验证和序列化
- 版本兼容性管理

**特点：**
- 使用Pydantic进行数据验证
- 清晰的API契约定义
- 支持文档自动生成

### 6. 配置管理 (Config)

**职责：**
- 统一管理应用配置
- 环境变量处理
- 配置验证和默认值

**特点：**
- 基于Pydantic的类型安全配置
- 支持多环境配置
- 配置项分组管理

## 依赖注入

使用FastAPI的依赖注入系统管理各层之间的依赖关系：

```python
# dependencies.py
@lru_cache()
def get_camera_repository() -> ICameraRepository:
    return MemoryCameraRepository()

@lru_cache()
def get_detection_service(
    detection_repo: IDetectionRepository = Depends(get_detection_repository),
    camera_repo: ICameraRepository = Depends(get_camera_repository),
    config_repo: IConfigRepository = Depends(get_config_repository)
) -> DetectionService:
    return DetectionService(detection_repo, camera_repo, config_repo)
```

## 设计原则

### 1. 单一职责原则 (SRP)
每个类和模块都有明确的单一职责，便于维护和测试。

### 2. 依赖倒置原则 (DIP)
高层模块不依赖低层模块，都依赖于抽象接口。

### 3. 开闭原则 (OCP)
对扩展开放，对修改关闭。可以轻松添加新的存储后端或业务功能。

### 4. 接口隔离原则 (ISP)
定义细粒度的接口，避免客户端依赖不需要的方法。

### 5. 里氏替换原则 (LSP)
子类可以替换父类而不影响程序正确性。

## 数据流

### 检测请求流程

```
1. HTTP请求 → DetectionController
2. 参数验证 → DetectionService
3. 业务逻辑处理 → 调用Core组件
4. 结果保存 → DetectionRepository
5. 响应构建 → HTTP响应
```

### 摄像头管理流程

```
1. HTTP请求 → CameraController
2. 参数验证 → CameraService
3. 业务逻辑处理 → CameraRepository
4. 状态更新 → 响应构建
5. HTTP响应
```

## 扩展性

### 添加新的存储后端

1. 实现仓库接口
2. 更新依赖注入配置
3. 无需修改业务逻辑

### 添加新的业务功能

1. 定义新的领域实体
2. 创建对应的仓库接口
3. 实现业务服务
4. 添加API控制器

### 添加新的API版本

1. 创建新的DTO定义
2. 添加版本化的控制器
3. 保持向后兼容

## 测试策略

### 单元测试
- 每层独立测试
- 使用Mock对象隔离依赖
- 高代码覆盖率

### 集成测试
- 测试层间交互
- 端到端API测试
- 数据库集成测试

### 测试文件结构
```
tests/
├── test_controllers.py    # 控制器层测试
├── test_services.py       # 服务层测试
├── test_repositories.py   # 仓库层测试
└── test_api.py           # 集成测试
```

## 性能考虑

### 缓存策略
- 使用`@lru_cache`缓存依赖实例
- 仓库层实现查询缓存
- 配置热重载支持

### 异步处理
- 服务层支持异步操作
- 批量检测并行处理
- 非阻塞I/O操作

### 资源管理
- 连接池管理
- 内存使用优化
- 优雅关闭机制

## 安全考虑

### 认证授权
- API密钥认证
- 请求频率限制
- 输入参数验证

### 数据安全
- 敏感信息加密
- 日志脱敏处理
- 安全配置管理

## 监控和日志

### 系统监控
- 性能指标收集
- 健康检查端点
- 资源使用监控

### 日志管理
- 结构化日志记录
- 日志级别控制
- 日志轮转和清理

## 部署和运维

### 容器化部署
- Docker镜像构建
- 多环境配置
- 服务编排

### 配置管理
- 环境变量配置
- 配置文件管理
- 热更新支持

这个架构设计确保了系统的可维护性、可扩展性和可测试性，为未来的功能扩展和技术演进提供了坚实的基础。