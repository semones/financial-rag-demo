"""
历史记录存储模块
"""
import os
import json
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict
from typing import Sequence


def get_history(session_id):
    """返回一个聊天记录对象"""
    return FileChatMessageHistory(session_id, "./chat_history")

# 历史记录存储服务
class FileChatMessageHistory(BaseChatMessageHistory):

    def __init__(self, session_id, storage_path):
        self.session_id = session_id
        self.storage_path = storage_path
        # 完整的文件路径
        self.file_path = os.path.join(self.storage_path, self.session_id)
        # 确保文件夹存在
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)


    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        """添加新记录"""
        all_messages = list(self.messages)
        all_messages.extend(messages)
        new_messages = [message_to_dict(message) for message in all_messages]
        # 整体写入文件而不是仅附加
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(new_messages, f)


    @property  # @property 将 messages 方法变成成员属性
    def messages(self) -> list[BaseMessage]:
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                message_data = json.load(f)
                return messages_from_dict(message_data)
        # 分别处理不同异常
        except FileNotFoundError:
            print("📁 文件不存在")
            return []
        except json.JSONDecodeError as e:
            print(f"📄 JSON 格式错误：{e.msg}，位置：{e.pos}")
            return []


    def clear(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump([], f)