#!/bin/bash

# 宿主机启动脚本
# 自动激活conda环境并启动服务

echo "🔧 激活conda环境: ennergy"
source $(conda info --base)/etc/profile.d/conda.sh
conda activate ennergy

echo "✅ 环境激活成功"
echo "🐍 Python版本: $(python --version)"
echo "📦 当前环境: $CONDA_DEFAULT_ENV"

echo "🚀 启动宿主机服务..."
python run_host.py