# 知识库更新主程序，streamlit，后续记得更新为flask或者Django
# 用来做网页中的部分逻辑，比如上传等，而knowledge_base是在知识库里面进行的逻辑
# 当streamlit的web元素发生变化时，会自动更新重新更新一遍——这会导致状态的丢失！！
# 意思是变量会丢失，可以用session_state来保存变量
import time

import streamlit as st
from twisted.application.strports import service

from knowledge_base import KnowledgeBaseService
st.title("知识库更新程序")

# file_uploader
uploader_file = st.file_uploader(
    "请上传文件",
    type=["txt", "md", "pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx"],
    accept_multiple_files=False,# False 表示只能上传一个文件
)


# 本质上来说session_state是一个字典，里面可以保存变量
if "service" not in st.session_state:
    st.session_state["service"] = KnowledgeBaseService()


if uploader_file is not None:
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size / 1024 # KB

    st.subheader(f"文件名{file_name}")
    st.write(f"文件类型:{file_type} | 大小:{file_size}KB")

    text = uploader_file.getvalue().decode("utf-8")
    with st.spinner("载入知识库中……"):
        time.sleep(1)
        result = st.session_state["service"].upload_by_str(text, file_name)
        st.write(text+"\n"+result)
