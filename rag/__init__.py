# rag/__init__.py
"""
RAG 服务核心模块
"""

from .config import *
from .core import get_system_status
from .initialization import do_initialize
from .retrieval import process_query

# 定义公共接口
__all__ = [
    'do_initialize',
    'process_query',
    'get_system_status',
    'EMBEDDING_MODEL',
    'RERANKER_MODEL',
    'USE_FP16',
    'VECTOR_DB_PATH',
    'PARENT_STORE_PATH',
    'DOCS_PATH',
    'IMAGE_DIR',
    'ALLOWED_EXTENSIONS'
]
