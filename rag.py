"""
RAG 模块
"""
from retriever_connector import RetrieverConnectionService
from langchain_community.embeddings import DashScopeEmbeddings
import config_data as config
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_models import ChatTongyi
from langchain_core.documents import Document
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from file_history_store import get_history


# RAG 服务
class RagService(object):

    def __init__(self):
        # 初始化检索器
        self.vector_service = RetrieverConnectionService(
            embedding=DashScopeEmbeddings(model=config.embedding_model_name)
        )

        # 用 from_messages 创建一个提示词模板对象
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", "你是一位专业的理财投资顾问。你的回答必须严格基于以下“参考资料”中的内容，不要使用外部知识。"
                 "如果参考资料中没有提供足够的信息来回答用户的问题，请礼貌地告知用户“该信息未在知识库中找到，建议联系人工客服”。"
                 "参考资料：{context}。在回答时，请保持专业、清晰、简洁的风格。"
                 "如果用户询问具体业务（如收益率、起投金额、期限等），请直接引用业务条款中的数字，并说明该业务的风险等级。"
                 "如果回答涉及多个业务，请使用列表形式逐条说明，每条包含业务名称、关键参数（收益率、起投金额等）和风险等级。"),
                # "history" 是一个列表，里面包含 HumanMessage 和 AIMessage 两种对象
                # 最终给模型的是一个列表，开始是 SystemMessage，中间是历史记录，最后又有一个 HumanMessage 类型的用户新提问
                MessagesPlaceholder("history"),
                ("user", "请回答用户提问：{input}")
            ]
        )

        self.chat_model = ChatTongyi(model=config.chat_model_name) # type: ignore

        # 总链路，self.chain 的类型是 RunnableWithMessageHistory
        self.chain = self.__get_chain()

    # 前面带 __ 表示私有方法
    def __get_chain(self):
        """构建链路"""
        # 调用 VectorStoreService 类型实例 vector_service 的 get_retriever 方法
        # 把 Chroma 类型的实例 vector_store 转换为 VectorStoreRetriever 类型并返回给 retriever
        # retriever 就是一个已经连接数据库的向量检索器
        retriever = self.vector_service.get_retriever()

        def format_document(docs: list[Document]) -> str:
            if not docs:
                return "无相关参考资料！"

            formatted_str = ""
            for doc in docs:
                formatted_str += f"文档片段：{doc.page_content}\n文档元数据：{doc.metadata}\n\n"

            return formatted_str

        def format_for_retriever(value: dict) -> str:
            """取用户输入的字符串"""
            # 接收 {"input": "prompt", "history": [...]}
            # 返回 "prompt"
            return value["input"]

        def format_for_prompt_template(value: dict) -> dict:
            """格式化字典"""
            # value = {
            #      "input": {
            #          "input": "prompt",
            #          "history": [...]
            #          },
            #      "context": "..."
            #      }
            new_value = {}
            new_value["input"] = value["input"]["input"]      # "prompt"
            new_value["history"] = value["input"]["history"]  # "history"
            new_value["context"] = value["context"]           # "context"

            return new_value


        # RAG 链路
        chain = (  # chain 是 RunnableSerializable 类型
            # 已经有用户输入和历史记录，现在再加入检索文本
            {
                "input": RunnablePassthrough(),  # 原样传入
                           # 1. RunnableLambda(format_for_retriever) 提取用户输入的字符串
                "context": RunnableLambda(format_for_retriever)
                           # 2. retriever 接收到字符串后，先自动生成向量，然后检索数据库，最终返回一个包含所有匹配文本的列表
                           | retriever
                           # 3. format_document 把列表拼接成字符串，就是最终 context 的值
                           | RunnableLambda(format_document)
            }
            # 4. 返回一个包含 input、context、history 的字典
            | RunnableLambda(format_for_prompt_template)
            # 5. 把字典传入 prompt_template 实例补全占位符，创建模板对象
            | self.prompt_template
            # 把提示词模板隐式转换成消息列表，传入大模型
            | self.chat_model
            # 把模型返回的 AIMessage 对象转换为字符串
            | StrOutputParser()
        )

        # RunnableWithMessageHistory 对原有链进行增强：附加历史消息
        # 1. 把 session_id 传入 get_history，返回一个继承于 BaseChatMessageHistory 名为 FileChatMessageHistory 的对象
        # 2. FileChatMessageHistory 内部调用成员属性 messages 返回一个历史消息列表 list[BaseMessage]：[HumanMessage(...), AIMessage(...)]
        # 3. 把用户原输入的字符串和历史记录列表打包成一个字典，{"input": "prompt"} 变成 {"input": "prompt", "history": [...]}
        # 4. 把上一步的字典传入 chain，开始 RAG 链路
        conversation_chain = RunnableWithMessageHistory(  # 传入的是 {"input": "prompt"} 和 session_config = {"configurable": {"session_id": "user_001",}}
            chain,                          # RAG 流程链路
            get_history,                    # file_history_store.py 模块中定义的方法，期望一个 session_id
            input_messages_key="input",     # 告诉 RunnableWithMessageHistory 哪个是用户原始输入
            history_messages_key="history"  # 告诉 RunnableWithMessageHistory 把历史记录添加到哪个键
        )

        return conversation_chain