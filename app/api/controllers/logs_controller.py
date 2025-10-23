"""
日志控制器
处理日志查询和管理相关的HTTP请求
"""
import os
from fastapi import APIRouter, HTTPException, status, Depends, Query
from fastapi.responses import StreamingResponse
from datetime import datetime, timedelta
from typing import Optional

from app.dto.requests import LogQueryRequest
from app.dto.responses import LogResponse, BaseResponse
from app.services import SystemService
from app.api.dependencies import get_system_service

logs_router = APIRouter(tags=["日志"])


@logs_router.get("/logs", response_model=LogResponse)
async def get_logs(
    start_time: Optional[datetime] = Query(None, description="开始时间"),
    end_time: Optional[datetime] = Query(None, description="结束时间"),
    level: Optional[str] = Query(None, description="日志级别"),
    category: Optional[str] = Query(None, description="日志分类"),
    limit: int = Query(100, ge=1, le=1000, description="返回条数"),
    offset: int = Query(0, ge=0, description="偏移量"),
    system_service: SystemService = Depends(get_system_service)
):
    """
    获取系统日志
    """
    try:
        # 构建查询请求
        query = LogQueryRequest(
            start_time=start_time,
            end_time=end_time,
            level=level,
            category=category,
            limit=limit,
            offset=offset
        )
        
        # 调用服务层获取日志
        result = await system_service.get_logs(query)
        
        return LogResponse(
            logs=[
                {
                    "id": log["id"],
                    "timestamp": log["timestamp"],
                    "level": log["level"],
                    "message": log["message"],
                    "category": log["category"],
                    "details": log["details"]
                }
                for log in result["logs"]
            ],
            total=result["total"],
            page=result["page"],
            page_size=result["page_size"],
            start_time=result["start_time"],
            end_time=result["end_time"],
            success=True,
            message="获取日志成功"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取日志失败: {str(e)}"
        )


@logs_router.delete("/logs/cleanup", response_model=BaseResponse)
async def cleanup_old_logs(
    days: int = Query(30, ge=1, le=365, description="保留天数"),
    system_service: SystemService = Depends(get_system_service)
):
    """
    清理旧日志
    """
    try:
        result = await system_service.clear_old_logs(days)
        
        return BaseResponse(
            success=result["success"],
            message=f"清理完成，删除了 {result.get('deleted_count', 0)} 条日志",
            data={
                "deleted_count": result.get("deleted_count", 0),
                "cutoff_time": result.get("cutoff_time")
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"清理日志失败: {str(e)}"
        )


# 兼容旧API的文件日志接口
@logs_router.get("/logs/files")
async def get_log_files():
    """
    获取日志文件列表（兼容旧API）
    """
    try:
        logs_dir = "logs"
        if not os.path.exists(logs_dir):
            return {
                "files": [],
                "total_count": 0
            }
        
        import glob
        log_files = []
        for file_path in glob.glob(os.path.join(logs_dir, "*.log*")):
            if os.path.isfile(file_path):
                stat = os.stat(file_path)
                log_files.append({
                    "filename": os.path.basename(file_path),
                    "size": stat.st_size,
                    "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
        
        # 按修改时间排序，最新的在前
        log_files.sort(key=lambda x: x["modified_time"], reverse=True)
        
        return {
            "files": log_files,
            "total_count": len(log_files)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取日志文件列表失败: {str(e)}"
        )


@logs_router.get("/logs/files/{filename}")
async def get_log_file_content(
    filename: str,
    lines: int = Query(100, ge=1, le=10000, description="返回行数"),
    tail: bool = Query(True, description="是否从文件末尾读取")
):
    """
    获取指定日志文件的内容（兼容旧API）
    """
    try:
        log_path = os.path.join("logs", filename)
        
        # 安全检查，防止路径遍历攻击
        if not os.path.exists(log_path) or ".." in filename:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日志文件不存在"
            )
        
        with open(log_path, 'r', encoding='utf-8') as f:
            if tail:
                # 读取文件末尾指定行数
                all_lines = f.readlines()
                content_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
            else:
                # 读取文件开头指定行数
                content_lines = []
                for i, line in enumerate(f):
                    if i >= lines:
                        break
                    content_lines.append(line)
        
        return {
            "filename": filename,
            "lines_count": len(content_lines),
            "content": "".join(content_lines),
            "timestamp": datetime.now().isoformat()
        }
        
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日志文件不存在"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"读取日志文件失败: {str(e)}"
        )


@logs_router.get("/logs/files/{filename}/stream")
async def stream_log_file_content(filename: str):
    """
    实时流式读取日志文件内容（兼容旧API）
    """
    try:
        log_path = os.path.join("logs", filename)
        
        # 安全检查
        if not os.path.exists(log_path) or ".." in filename:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="日志文件不存在"
            )
        
        def generate():
            import time
            with open(log_path, 'r', encoding='utf-8') as f:
                # 先读取现有内容
                f.seek(0, 2)  # 移动到文件末尾
                while True:
                    line = f.readline()
                    if line:
                        yield f"data: {line}\n\n"
                    else:
                        time.sleep(0.1)  # 等待新内容
        
        return StreamingResponse(
            generate(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"流式读取日志失败: {str(e)}"
        )