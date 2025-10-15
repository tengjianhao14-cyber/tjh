from rag.core import set_retriever, set_initialized,_retriever,get_retriever
from rag.config import *
from rag.retrieval import setup_retriever
from rag.rerank import setting_reranker
from utils.lock_utils import acquire_init_lock, release_init_lock
import fcntl
import time
import torch
import os
import logging
logger = logging.getLogger("RAG-Service")

def initialize_system(force_rebuild=False):
    try:
        # 初始化重排序模型
        reranker = setting_reranker()
        logger.info(f"重排序模型加载成功 (FP16: {USE_FP16})")

        # 设置向量存储
        retriever = setup_retriever(force_rebuild)
        if retriever is None:
            logger.error("setup_retriever 返回 None，检索器初始化失败")
            return False
        #设置全局向量存储
        set_retriever(retriever)
        if get_retriever is None:
            logger.error("set_retriever 后 _retriever 仍为 None，检索器设置失败")
            return False

        logger.info(f"系统初始化完成")
        return True
    except Exception as e:
        logger.error(f"初始化失败: {str(e)}")
        return False


def do_initialize():
    if getattr(do_initialize, "_initialized", False):
        return True
    logger.setLevel(logging.INFO)

    if os.path.exists(INIT_FLAG_PATH):
        logger.info("检测到初始化标记，加载现有知识库")
        if initialize_system():
            set_initialized(True)
            return True
        return False

    lock_file = acquire_init_lock(INIT_LOCK_PATH, logger)
    if not lock_file:
        return False

    try:
        if os.path.exists(INIT_FLAG_PATH):
            logger.info("其他进程已完成初始化，直接加载")
            return initialize_system()

        logger.info("开始构建知识库...")
        if initialize_system():
            with open(INIT_FLAG_PATH, 'w') as flag_file:
                flag_file.write(str(time.time()))
            set_initialized(True)
            logger.info("知识库构建完成")
            return True

        logger.error("知识库构建失败")
        return False
    finally:
        release_init_lock(lock_file)
    setattr(do_initialize, "_initialized", True)
