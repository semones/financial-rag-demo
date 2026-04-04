"""
智能对话界面
"""
import streamlit as st
from rag import RagService
import config_data as config
from collections.abc import Generator


# 标题
st.title("金融业务智能客服")
# 分隔符
st.divider()

# Streamlit 是一种声明式库，理解为导入时就有一个全局的实例
# Streamlit 每次交互都会从头到尾重新执行整个脚本，所以使用 session_state 持久化保存数据
# session_state 是一个字典，内置 message 字段对应一个列表，存储字典形式的历史记录
if "message" not in st.session_state:
    st.session_state["message"] = [{"role": "assistant", "content": "你好，请问有什么可以帮助您？"}]

if "rag" not in st.session_state:
    # 创建一个 RagService 实例，一切的开端
    st.session_state["rag"] = RagService()

# chat_message 创建气泡框，write 把文字写入气泡框
for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

# 在页面最下方提供用户输入栏
prompt = st.chat_input()

if prompt:  # True or False
    # 在页面输出用户的提问
    st.chat_message("user").write(prompt)
    # 用 append 把用户提问加入 message 对应的历史记录列表里
    st.session_state["message"].append({"role": "user", "content": prompt})

    ai_res_list = []
    # 用 spinner 显示一个加载动画
    with st.spinner("思考中..."):
        # st.session_state["rag"] 指向一个 RagService 实例
        # 把 prompt 包装成字典传入到实例的 self.chain 中，这是链的初始数据
        # session_config 用于区分不同用户的历史记录
        res_stream = st.session_state["rag"].chain.stream({"input": prompt}, config.session_config)

        def capture(generator: Generator[str, None, None], cache_list: list):
            for chunk in generator:
                cache_list.append(chunk)
                yield chunk

        st.chat_message("assistant").write_stream(capture(res_stream, ai_res_list))
        # 用 append 把模型回复加入 message 对应的历史记录列表里
        st.session_state["message"].append({"role": "assistant", "content": "".join(ai_res_list)})