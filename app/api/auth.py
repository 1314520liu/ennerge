import os
from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取API密钥
API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "X-API-Key"

# 定义API密钥头部
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# API密钥认证依赖项
async def api_key_auth(api_key: str = Security(api_key_header)):
    """
    验证API密钥
    """
    # 如果未设置API密钥，则跳过认证（不推荐在生产环境中这样做）
    if not API_KEY:
        return True
    
    if api_key == API_KEY:
        return True
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的API密钥",
        headers={"WWW-Authenticate": "ApiKey"},
    )