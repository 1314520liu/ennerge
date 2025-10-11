import os
import logging
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
log_level = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# 导入路由
from app.api.routes import detection_router, camera_router, system_router, logs_router
from app.api.auth import api_key_auth

# 创建FastAPI应用
app = FastAPI(
    title="教室人体检测系统",
    description="基于计算机视觉的教室人体检测系统API",
    version="1.0.0",
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该限制来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(detection_router, prefix="/api", dependencies=[Depends(api_key_auth)])
app.include_router(camera_router, prefix="/api", dependencies=[Depends(api_key_auth)])
app.include_router(system_router, prefix="/api", dependencies=[Depends(api_key_auth)])
app.include_router(logs_router, prefix="/api", dependencies=[Depends(api_key_auth)])



# 根路由
@app.get("/")
async def root():
    return {"message": "教室人体检测系统API", "status": "running"}

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# 启动事件
@app.on_event("startup")
async def startup_event():
    from app.core.detector import get_detector
    
    logger.info("正在初始化人体检测器...")
    try:
        detector = get_detector()
        logger.info(f"人体检测器初始化成功，使用模型: {detector.model_path}")
    except Exception as e:
        logger.error(f"人体检测器初始化失败: {str(e)}")
        raise
    
    logger.info("应用启动成功")

# 关闭事件
@app.on_event("shutdown")
async def shutdown_event():
    from app.core.detector import get_detector
    
    logger.info("正在关闭人体检测器...")
    try:
        detector = get_detector()
        detector.release()
        logger.info("人体检测器关闭成功")
    except Exception as e:
        logger.error(f"人体检测器关闭失败: {str(e)}")
    
    logger.info("应用关闭成功")

# 启动服务器
if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    
    uvicorn.run("app.main:app", host=host, port=port, reload=debug)