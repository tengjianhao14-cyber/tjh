# utils/file_store.py
import json
import os
from langchain.storage import LocalFileStore
from langchain.schema import Document
from typing import List, Tuple, Optional

# 自定义 LocalFileStore 支持 Document 对象存储
class CustomLocalFileStore(LocalFileStore):
    def __init__(self, root_path: str):
        super().__init__(root_path)
        if not os.path.exists(self.root_path):
            os.makedirs(self.root_path)

    def _get_doc_path(self, key: str) -> str:
        """生成文档的存储路径"""
        return os.path.join(self.root_path, f"{key}.json")

    def add(self, key: str, document: Document) -> None:
        """添加 Document 到存储"""
        with open(self._get_doc_path(key), "w", encoding="utf-8") as f:
            json.dump({
                "page_content": document.page_content,
                "metadata": document.metadata
            }, f, ensure_ascii=False)

    def get(self, key: str) -> Optional[Document]:
        """从存储中获取 Document"""
        if not self.contains(key):
            return None
        with open(self._get_doc_path(key), "r", encoding="utf-8") as f:
            data = json.load(f)
        return Document(page_content=data["page_content"], metadata=data["metadata"])

    def delete(self, key: str) -> None:
        """删除 Document"""
        if self.contains(key):
            os.remove(self._get_doc_path(key))

    def contains(self, key: str) -> bool:
        """检查是否包含指定 key 的 Document"""
        return os.path.exists(self._get_doc_path(key))

    def mset(self, key_value_pairs: List[Tuple[str, Document]]) -> None:
        """批量存储 Document 对象"""
        for key, value in key_value_pairs:
            self.add(key, value)

    def mget(self, keys: List[str]) -> List[Optional[Document]]:
        """从存储中批量获取 Document"""
        return [self.get(key) for key in keys]
