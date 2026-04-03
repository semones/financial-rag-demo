"""
知识库模块
"""
import os
import config_data as config
import hashlib
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime


def check_md5(md5_str: str):
    """检查传入的 md5 字符串是否被处理过"""
    if not os.path.exists(config.md5_path):
        # 检测 md5 记录文件是否存在，不存在则创建
        open(config.md5_path, 'w', encoding='utf-8').close()
        return False
    else:
        for line in open(config.md5_path, 'r', encoding='utf-8').readlines():  # 逐行遍历文件
            line = line.strip()  # 对每一行字符串处理首尾的空格和换行符
            if line == md5_str:
                return True      # 已处理过

        return False


def save_md5(md5_str: str):
    """将传入的 md5 字符串记录到文件保存"""
    with open(config.md5_path, 'a', encoding='utf-8') as f:
        f.write(md5_str + '\n')


def get_string_md5(input_str: str, encoding='utf-8'):
    """将传入的字符串转换为 md5 字符串"""
    
    # 将字符串转换为 bytes 字节序列
    str_bytes = input_str.encode(encoding=encoding)

    md5_obj = hashlib.md5()        # 创建一个 MD5 哈希对象
    md5_obj.update(str_bytes)      # 将字节序列输入计算器
    md5_hex = md5_obj.hexdigest()  # 计算 MD5 十六进制 32 位字符串

    return md5_hex


# 知识库服务
class KnowledgeBaseService(object):

    def __init__(self):
        # 如果存放数据库的文件夹不存在则创建，如果存在则跳过
        os.makedirs(config.persist_directory, exist_ok=True)

        # 初始化向量库连接信息
        self.chroma = Chroma(
            collection_name=config.collection_name,
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4"),
            persist_directory=config.persist_directory
        )

        # 初始化文本分割器
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=config.separators,
            length_function=len
        )

    def upload_by_str(self, data: str, filename):
        """数据入库"""
        # 先得到整个文件的 md5 值
        md5_hex = get_string_md5(data)

        if check_md5(md5_hex):
            return "[跳过] 内容已经存在向量库中"
        
        # 将超过规定长度的文本切分成多个块
        if len(data) > config.chunk_size:
            # 把文本切分成多个字符串存入一个列表
            knowledge_chunks: list[str] = self.spliter.split_text(data)
        else:
            knowledge_chunks = [data]
        

        # 用一个字典定义元数据格式
        metadata = {
            "source": filename,
            # datatime.now 获取当前时间返回一个 datetime 对象
            # strftime 规格化时间 2026-01-01 00:00:00
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator": "Semones"
        }

        # 把内容加载到向量库
        self.chroma.add_texts(
            knowledge_chunks,
            # 列表推导式，metadata 是要存入列表的数据
            # _ 表示不关心 knowledge_chunks 中元素的值，只在乎元素个数 (使遍历的次数相同)
            metadatas=[metadata for _ in knowledge_chunks]
        )

        save_md5(md5_hex)

        return "[成功] 内容已成功载入向量库"