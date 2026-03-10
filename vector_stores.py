# 向量存储服务
# 获取检索器并用于加入链
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings

import config_data as config

class VectorStoreService(object):
    def __init__(self, embedding):
        """
        :param embedding: 嵌入模型的传入
        """
        self.embedding = embedding
        self.vector_store = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embedding,
            persist_directory=config.persist_directory,
        )
    def get_retriever(self):
        """返回向量检索器，方便加入chain"""
        return self.vector_store.as_retriever(search_kwargs={"k":  config.similarity_threshold})

if __name__ == "__main__":
    vector_store_service = VectorStoreService(DashScopeEmbeddings(model="text-embedding-v4",dashscope_api_key=config.dashscope_api_key))
    retriever = vector_store_service.get_retriever()
    print(retriever)
    retriever.invoke("你好")
    print(retriever.invoke("你好"))