from concurrent.futures import ThreadPoolExecutor
from langchain_community.document_loaders import (
    DirectoryLoader, UnstructuredMarkdownLoader,
    UnstructuredPDFLoader, TextLoader,
    UnstructuredWordDocumentLoader
)
from rag.config import DOCS_PATH
import os
import logging
logger = logging.getLogger("RAG-Service")

def load_documents_parallel():
    logger.info(f"文档路径: {os.path.abspath(DOCS_PATH)}")
    if not os.path.exists(DOCS_PATH):
        logger.warning(f"文档目录不存在，创建空目录: {DOCS_PATH}")
        os.makedirs(DOCS_PATH, exist_ok=True)

    loaders = [
        DirectoryLoader(DOCS_PATH, glob="**/*.md", loader_cls=UnstructuredMarkdownLoader),
        DirectoryLoader(DOCS_PATH, glob="**/*.pdf", loader_cls=UnstructuredPDFLoader),
        DirectoryLoader(DOCS_PATH, glob="**/*.txt", loader_cls=TextLoader),
        DirectoryLoader(DOCS_PATH, glob="**/*.docx", loader_cls=UnstructuredWordDocumentLoader),
    ]

    docs = []
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count())) as executor:
        futures = {executor.submit(loader.load): loader for loader in loaders}
        for future in futures:
            loader_type = futures[future].__class__.__name__
            try:
                result = future.result()
                if result:
                    docs.extend(result)
                    logger.info(f"从 {loader_type} 加载了 {len(result)} 个文档")
                else:
                    logger.info(f"{loader_type} 未找到文档")
            except Exception as e:
                logger.error(f"{loader_type} 文档加载失败: {str(e)}")
    return docs
