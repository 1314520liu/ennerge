FROM python:3.9-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    libgl1-mesa-dri \
    libglib2.0-0 \
    wget \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 创建模型目录
RUN mkdir -p /app/models

# 首先复制requirements.txt（依赖文件）
COPY requirements.txt .

# 安装Python依赖（这一层会被缓存，除非requirements.txt改变）
# 使用pip缓存来加速重复构建
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --retries 5 --timeout 30 -r requirements.txt

# 复制配置文件和模型相关文件（不经常变化）
COPY .env.example .
COPY models/ ./models/
COPY config/ ./config/

# 最后复制应用代码（经常变化的部分）
COPY app/ ./app/
COPY run.py .
COPY download_models.py .

# 创建.env文件（如果不存在）
RUN if [ ! -f .env ]; then cp .env.example .env; fi

# 暴露端口
EXPOSE 5300

# 启动应用
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5300"]