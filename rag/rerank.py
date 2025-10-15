from rag.config import *
from FlagEmbedding import FlagReranker
from rag.core import set_reranker
import os
import logging
logger = logging.getLogger("RAG-Service")


def setting_reranker():
    # 初始化重排序模型
    logger.info("加载重排序模型...")
    logger.info(f"GPU可用性: {USE_FP16}, 使用FP16: {USE_FP16}")
    model_cache_path = MODEL_CACHE_PATH
    model_dir = os.path.join(
        model_cache_path,
        f"models--{RERANKER_MODEL.replace('/', '--')}",
        "snapshots"
    )
    if os.path.exists(model_dir):
        # 获取最新的 snapshot ID
        snapshots = sorted(os.listdir(model_dir))
        if snapshots:
            latest_snapshot = snapshots[-1]
            model_cache_path = os.path.join(model_dir, latest_snapshot)
            logger.info(f"使用模型快照: {latest_snapshot}")
    logger.info(f"重排序模型缓存路径: {model_cache_path}")
    reranker = FlagReranker(model_cache_path, use_fp16=USE_FP16)
    set_reranker(reranker)
    logger.info(f"重排序模型加载成功 (FP16: {USE_FP16})")
    return reranker
