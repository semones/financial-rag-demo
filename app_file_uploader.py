"""
数据上传界面
"""


import streamlit as st
import time
from knowledge_base import KnowledgeBaseService


st.title("知识库更新服务")

uploader_file = st.file_uploader(
    "上传一个`.txt`文件",
    type=['txt'],
    accept_multiple_files=False  # 仅接收单文件
)


# 持久化服务
if "service" not in st.session_state:
    st.session_state["service"] = KnowledgeBaseService()


if uploader_file is not None:
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size / 1024  # KB

    st.subheader(f"文件名：{file_name}")
    st.write(f"格式：{file_type} | 大小：{file_size:.2f} KB")

    text = uploader_file.getvalue().decode("utf-8")

    with st.spinner("载入知识库中..."):
        # 让动画至少持续 1 秒
        time.sleep(1)
        result = st.session_state["service"].upload_by_str(text, file_name)
        st.write(result)