import os
from rag.initialization import do_initialize
import threading
from rag.config import INIT_LOCK_PATH
import torch

os.makedirs("./logs", exist_ok=True)

# Gunicorn基本配置
bind = "0.0.0.0:5000"
workers = 2
timeout = 3000
preload_app = True
accesslog = "./logs/gunicorn_access.log"
errorlog = "./logs/gunicorn_error.log"

# 添加自定义日志格式
from utils.logging import setup_logger
logger = setup_logger()


def post_worker_init(worker):
    logger.info(f"Worker {worker.pid} 初始化开始...")
    
    def init_with_timeout():
        if do_initialize():
            logger.info(f"Worker {worker.pid} 初始化成功")
        else:
            logger.error(f"Worker {worker.pid} 初始化失败")
            os._exit(1)
    
    init_thread = threading.Thread(target=init_with_timeout)
    init_thread.start()
    init_thread.join(timeout=3000.0)
    
    if init_thread.is_alive():
        logger.error("初始化超时，终止进程")
        os._exit(1)


def on_exit(server):
    logger.info("主进程退出，清理资源...")
    # 删除锁文件
    if os.path.exists(INIT_LOCK_PATH):
        try:
            os.unlink(INIT_LOCK_PATH)
            logger.info("清理初始化锁文件")
        except Exception as e:
            logger.error(f"清理锁文件失败: {str(e)}")


def worker_exit(server, worker):
    logger.info(f"Worker {worker.pid} 退出")


def worker_int(worker):
    logger.warning(f"Worker {worker.pid} 接收中断信号")
