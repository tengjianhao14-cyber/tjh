from langchain_huggingface import HuggingFaceEmbeddings
from rag.config import *
from rag.core import set_embedding
import logging
logger = logging.getLogger("RAG-Service")

def setting_embedding():
    logger.info("加载嵌入模型...")
    logger.info(f"当前使用device: {DEVICE}")
    embedding = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={'device': DEVICE, 'local_files_only': True},
                encode_kwargs={'normalize_embeddings': True},
                cache_folder=MODEL_CACHE_PATH
            )
    set_embedding(embedding)
    logger.info(f"嵌入模型缓存路径: {MODEL_CACHE_PATH}")
    return embedding
