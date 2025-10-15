import os
import torch

# 模型配置
EMBEDDING_MODEL = "BAAI/bge-m3"
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"
USE_FP16 = True  # torch.cuda.is_available()
DEVICE = "cpu"

if USE_FP16:
    DEVICE = "cuda"

# 路径配置
MODEL_CACHE_PATH = "/app/.cache/huggingface/hub"
BASE_DIR = os.getcwd()
VECTOR_DB_PATH = os.path.join(BASE_DIR, "data/vector_db")
PARENT_STORE_PATH = os.path.join(BASE_DIR, "data/parent_store")
DOCS_PATH = os.path.join(BASE_DIR, "docs1/md")
IMAGE_DIR = os.path.join(BASE_DIR, "docs1/images")
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif'}

# 初始化控制
INIT_LOCK_PATH = os.path.join(BASE_DIR, "init.lock")
INIT_FLAG_PATH = os.path.join(BASE_DIR, ".initialized")

# 环境变量
os.environ.update({
    "HF_HUB_DISABLE_SYMLINKS_WARNING": "1",
    "TOKENIZERS_PARALLELISM": "false",
    "TRANSFORMERS_OFFLINE": "1",
    "HF_DATASETS_OFFLINE": "1"
})
