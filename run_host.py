#!/usr/bin/env python3
"""
宿主机运行脚本 - 支持热重载
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """主函数"""
    # 确保在项目根目录
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # 设置环境变量
    os.environ['PYTHONPATH'] = str(project_root)
    
    # 启动命令 - 使用uvicorn的热重载功能
    cmd = [
        'uvicorn',
        'app.main:app',
        '--host', '0.0.0.0',
        '--port', '5300',
        '--reload',  # 启用热重载
        '--reload-dir', 'app',  # 监控app目录的变化
        '--log-level', 'info'
    ]
    
    print("🚀 启动宿主机服务 (支持热重载)...")
    print(f"📁 项目目录: {project_root}")
    print(f"🌐 服务地址: http://localhost:5300")
    print(f"📝 API文档: http://localhost:5300/docs")
    print("🔄 热重载已启用 - 修改代码后自动重启")
    print("-" * 50)
    
    try:
        # 运行服务
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except subprocess.CalledProcessError as e:
        print(f"❌ 服务启动失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()