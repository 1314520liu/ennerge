#!/usr/bin/env python3
"""
教室人体检测系统启动脚本
"""

import os
import sys
import argparse
import logging
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

def main():
    """
    主函数
    """
    # 解析命令行参数
    parser = argparse.ArgumentParser(description="教室人体检测系统")
    parser.add_argument(
        "--host", 
        type=str, 
        default=None,
        help="服务器主机地址（默认使用.env中的配置）"
    )
    parser.add_argument(
        "--port", 
        type=int, 
        default=None,
        help="服务器端口（默认使用.env中的配置）"
    )
    parser.add_argument(
        "--debug", 
        action="store_true", 
        help="启用调试模式"
    )
    parser.add_argument(
        "--reload", 
        action="store_true", 
        help="启用自动重载（开发模式）"
    )
    parser.add_argument(
        "--rtsp-url", 
        type=str, 
        default=None,
        help="RTSP摄像头URL（默认使用.env中的配置）"
    )
    args = parser.parse_args()
    
    # 加载环境变量
    load_dotenv()
    
    # 设置环境变量（命令行参数优先）
    if args.host:
        os.environ["HOST"] = args.host
    if args.port:
        os.environ["PORT"] = str(args.port)
    if args.debug:
        os.environ["DEBUG"] = "True"
    if args.rtsp_url:
        os.environ["DEFAULT_RTSP_URL"] = args.rtsp_url
    
    # 获取配置
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    reload = args.reload or debug
    
    # 启动服务器
    logger.info(f"正在启动服务器，地址: {host}:{port}，调试模式: {debug}，自动重载: {reload}")
    
    try:
        import uvicorn
        uvicorn.run(
            "app.main:app",
            host=host,
            port=port,
            reload=reload,
            log_level="debug" if debug else "info"
        )
    except ImportError:
        logger.error("无法导入uvicorn，请确保已安装: pip install uvicorn")
        sys.exit(1)
    except Exception as e:
        logger.error(f"启动服务器时出错: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()