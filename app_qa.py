# 主程序，启动对话web界面，后续同样记得更换
import time

import streamlit as st
import config_data as config
import config_data
from rag import RagService
st.title("智能客服为您服务")
st.divider()  # 分隔符
rag_service = RagService()

if "message" not in st.session_state:
    st.session_state["message"] = [{"role": "assistant", "content": "您好，我是客服小祥，请问有什么可以帮到您吗？"}]

if "rag" not in st.session_state:
    st.session_state["rag"] = rag_service

for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])


#在页面下方提供用户输入栏
prompt = st.chat_input("请输入问题")

if prompt:
    # 在页面输出用户的提问
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    with st.spinner("AI思考中"):
        time.sleep(3)
        res_stream = st.session_state["rag"].chain.stream({"input": prompt}, config.session_config)
        res =  st.chat_message("assistant").write_stream(res_stream)
        st.session_state["message"].append({"role": "assistant", "content": res})


