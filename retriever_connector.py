"""
检索器模块
"""
from langchain_chroma import Chroma
import config_data as config


# 检索器连接服务
class RetrieverConnectionService(object):

    def __init__(self, embedding):
        # 1. 接收一个嵌入模型
        self.embedding = embedding
        # 2. 初始化向量数据库连接信息
        self.vector_store = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embedding,
            persist_directory=config.persist_directory
        )


    def get_retriever(self):
        # 3. 用 as_retriever 把 Chroma 类型的实例 vector_store 转换为 VectorStoreRetriever 类型
        # 实现了数据库与检索器的连接，只差接收查询的字符串了
        return self.vector_store.as_retriever(
            search_type="mmr",
            search_kwargs={
                "fetch_k": 10,
                "lambda_mult": 0.5,
                "k": 5
            }
        )