from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain.retrievers import ParentDocumentRetriever
from utils.file_store import CustomLocalFileStore
from rag.config import *
from rag.embedding import setting_embedding
from rag.document_loader import load_documents_parallel
from rag.core import get_system_status,get_retriever, get_reranker
import time
import logging
logger = logging.getLogger("RAG-Service")

child_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    separators=["\n", "。", "！", "？"]
)

parent_splitter = RecursiveCharacterTextSplitter(
    chunk_size=2000,
    separators=["@@@"]
)


def setup_retriever(force_rebuild=False):
    # 检查是否需要重建
    try:
      if not force_rebuild and os.path.exists(INIT_FLAG_PATH):
          logger.info("加载现有向量数据库")
          embedding = setting_embedding()
          vectorstore = Chroma(
              collection_name="split_parents",
              embedding_function=embedding,
              persist_directory=VECTOR_DB_PATH
          )
          parent_store = CustomLocalFileStore(PARENT_STORE_PATH)
          retriever = ParentDocumentRetriever(
              vectorstore=vectorstore,
              docstore=parent_store,
              child_splitter=child_splitter,
              parent_splitter=parent_splitter
          )
          return retriever
      # 重建逻辑
      logger.info("构建新向量数据库")
  
      # 确保目录存在
      os.makedirs(VECTOR_DB_PATH, exist_ok=True)
      os.makedirs(PARENT_STORE_PATH, exist_ok=True)
  
      # 加载文档
      docs = load_documents_parallel()
  
      # 创建新的嵌入模型和向量库
      embedding = setting_embedding()
      # 创建新的向量存储（自动覆盖旧数据）
      vectorstore = Chroma(
          collection_name="split_parents",
          embedding_function=embedding,
          persist_directory=VECTOR_DB_PATH
      )
  
      # 创建新的父存储
      parent_store = CustomLocalFileStore(PARENT_STORE_PATH)
  
      # 创建检索器并添加文档
      retriever = ParentDocumentRetriever(
          vectorstore=vectorstore,
          docstore=parent_store,
          child_splitter=child_splitter,
          parent_splitter=parent_splitter
      )
      retriever.add_documents(docs)
  
      logger.info("向量数据库构建完成")
      return retriever
    except Exception as e:
        logger.error(f"加载现有向量数据库失败: {str(e)}")


def process_query(query, top_k=3):
    status, _, _ = get_system_status()
    query_retriever = get_retriever()
    
    if status != "ready":
        return {"error": "系统未初始化"}, 500

    if query_retriever is None:
        logger.error("检索器未正确初始化")
        return {"error": "检索器未正确初始化", "query": query}, 500

    try:
        logger.info(f"处理查询: '{query}'")
        start_time = time.time()

        # 1. 检索相关文档
        retrieved_docs = query_retriever.invoke(query)
        logger.info(f"检索到 {len(retrieved_docs)} 个文档")

        if not retrieved_docs:
            return {"query": query, "results": []}, 200

        # 2. 重排序
        query_reranker = get_reranker()
        pairs = [(query, doc.page_content) for doc in retrieved_docs]
        scores = query_reranker.compute_score(pairs)
        max_score = max(scores) if scores else 1
        normalized_scores = [s / max_score for s in scores] if max_score > 0 else scores

        # 3. 排序和选择
        sorted_docs = sorted(
            zip(retrieved_docs, normalized_scores),
            key=lambda x: x[1],
            reverse=True
        )

        # 4. 格式化结果
        results = []
        for i, (doc, score) in enumerate(sorted_docs[:top_k]):
            metadata = {k: str(v) for k, v in doc.metadata.items()} if hasattr(doc, 'metadata') else {}
            results.append({
                "rank": i + 1,
                "score": float(score),
                "content": doc.page_content,
                "metadata": metadata
            })

        elapsed = time.time() - start_time
        logger.info(f"查询处理完成，耗时: {elapsed:.2f}秒")
        return {
            "query": query,
            "processing_time": f"{elapsed:.2f}秒",
            "model": RERANKER_MODEL,
            "fp16": USE_FP16,
            "results": results
        }, 200
    except Exception as e:
        logger.error(f"查询处理出错: {str(e)}")
        return {"error": f"内部错误: {str(e)}", "query": query}, 500
