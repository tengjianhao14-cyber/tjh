# rag/logging_config.py
import logging
import sys
from logging.handlers import RotatingFileHandler

def setup_logger():
    # 创建主logger
    logger = logging.getLogger("RAG-Service")
    logger.setLevel(logging.INFO)
    
    # 防止日志传播到父logger
    logger.propagate = False
    
    # 创建控制台handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    # 创建文件handler（带轮转）
    file_handler = RotatingFileHandler(
        "./logs/rag_service.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 应用格式化器
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # 添加handlers
    if not logger.handlers:
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger