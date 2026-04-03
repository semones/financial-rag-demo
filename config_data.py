"""
配置文件
"""
md5_path = "./md5.txt"


# Chroma
collection_name = "rag"
persist_directory = "./chromadb"


# Splitter
chunk_size = 300
chunk_overlap = 30
separators = ["\n\n", "\n", ".", "!", "?", "。", "！", "？", " ", ""]


# RAG 用的模型
embedding_model_name = "text-embedding-v4"
chat_model_name = "qwen3-max"


# 历史记录区分 ID
session_config = {
    "configurable": {
        "session_id": "user_001.json",
    }
}