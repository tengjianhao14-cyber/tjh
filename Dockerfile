# 基于CUDA 12.6.2镜像构建，适配GPU环境
FROM swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/nvidia/cuda:12.6.0-cudnn-devel-ubuntu20.04
# 验证GPU驱动可用性（可选，用于调试）
CMD ["nvidia-smi"]

# 设置环境与系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    # 原有OCR/PDF处理依赖
    poppler-utils \
    tesseract-ocr \
    libtesseract-dev \
    libgl1-mesa-glx \
    libsm6 \
    libxext6 \
    libxrender1 \
    rm -rf /var/lib/apt/lists/*

# 安装Python 3.11（与原镜像版本保持一致）
RUN add-apt-repository ppa:deadsnakes/ppa && \
    apt-get update && \
    apt-get install -y python3.11 python3.11-pip && \
    # 建立Python软链接
    ln -s /usr/bin/python3.11 /usr/bin/python3 && \
    ln -s /usr/bin/python3.11 /usr/bin/python && \
    ln -s /usr/bin/pip3.11 /usr/bin/pip3 && \
    ln -s /usr/bin/pip3.11 /usr/bin/pip && \
    rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制应用文件
COPY app.py .
COPY gunicorn_config.py .
COPY requirements.txt .
COPY rag/ ./rag/
COPY utils/ ./utils/


# 创建必需目录（保留原有目录结构）
RUN mkdir -p \
    ./docs1/md \
    ./docs1/images \
    ./data/vector_db \
    ./data/parent_store \
    ./logs \
    /app/.cache/huggingface/hub

# 安装Python依赖（合并双方依赖）
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 暴露服务端口
EXPOSE 5000

# 启动命令（保留原有Gunicorn启动方式）
CMD ["gunicorn", "-c", "gunicorn_config.py", "app:app"]