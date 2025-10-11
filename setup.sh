#!/bin/bash

# 教室人体检测系统安装脚本

set -e

echo "=== 教室人体检测系统安装脚本 ==="
echo

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

echo "检测到Python版本: $PYTHON_VERSION"

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    echo "错误: 需要Python 3.8或更高版本"
    exit 1
fi

# 创建虚拟环境
echo "创建Python虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "安装依赖..."
pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 创建模型目录
echo "创建模型目录..."
mkdir -p models

# 下载模型
echo "下载YOLOv11n模型..."
python download_models.py --size n

# 创建.env文件
if [ ! -f ".env" ]; then
    echo "创建.env文件..."
    cp .env.example .env
    echo "请编辑.env文件配置系统参数"
fi

echo
echo "=== 安装完成 ==="
echo
echo "要启动系统，请运行:"
echo "source venv/bin/activate  # 激活虚拟环境"
echo "python run.py  # 启动服务器"
echo
echo "或者使用Docker:"
echo "docker-compose up -d  # 启动Docker容器"
echo

# 退出虚拟环境
deactivate