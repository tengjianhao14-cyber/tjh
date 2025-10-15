import os
import fcntl
import time
from rag.config import INIT_FLAG_PATH
import logging
logger = logging.getLogger("RAG-Service")

def acquire_init_lock(lock_path, logger):
    logger.info("尝试获取初始化锁...")
    try:
        lock_file = open(lock_path, 'w')
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        logger.info("成功获取初始化锁")
        return lock_file
    except (BlockingIOError, FileNotFoundError):
        logger.info("等待其他进程初始化...")
        start_time = time.time()
        while time.time() - start_time < 3000:
            if os.path.exists(INIT_FLAG_PATH):
                return None
            time.sleep(1)
        logger.error("等待初始化超时")
        return None
    except Exception as e:
        logger.error(f"获取锁失败: {str(e)}")
        return None

def release_init_lock(lock_file):
    if lock_file:
        try:
            fcntl.flock(lock_file, fcntl.LOCK_UN)
            lock_file.close()
        except Exception:
            pass
