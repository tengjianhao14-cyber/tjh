from rag.config import EMBEDDING_MODEL, RERANKER_MODEL, USE_FP16
from typing import Tuple, Dict, Any

# 全局状态
_embedding = None
_retriever = None
_reranker = None
_initialized = False


def set_retriever(retriever: Any):
    global _retriever
    _retriever = retriever


def set_reranker(reranker: Any):
    global _reranker
    _reranker = reranker


def set_embedding(embedding: Any):
    global _embedding
    _embedding = embedding


def set_initialized(status: bool):
    global _initialized
    _initialized = status


def get_retriever() -> Any:
    return _retriever


def get_reranker() -> Any:
    return _reranker


def get_embedding() -> Any:
    return _embedding
    

def get_system_status() -> Tuple[str, str, Dict[str, Any]]:
    if _retriever and _reranker and _initialized:
        return "ready", "系统运行正常", {
            "embedding_model": EMBEDDING_MODEL,
            "reranker_model": RERANKER_MODEL,
            "fp16": USE_FP16
        }
    return "initializing", "系统正在初始化", {}
