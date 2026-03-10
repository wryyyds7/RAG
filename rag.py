# rag核心服务————最重要的！
from distutils.dep_util import newer

from langchain_community.chat_models import ChatTongyi
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda

from config_data import embedding_model_name
from file_history_store import get_history
from vector_stores import VectorStoreService
from langchain_community.embeddings import DashScopeEmbeddings
import config_data as config
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


class RagService(object):
    def __init__(self):
        self.vector_service = VectorStoreService(
            embedding=DashScopeEmbeddings(model=config.embedding_model_name,dashscope_api_key=config.dashscope_api_key)
        )
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", "请以我提供的参考资料为主，简洁专业地回答我的问题，并在回答完之后把参考资料输出，参考资料为：{context}"),
                ("system", "而且我会提供用户的历史对话记录："),
                MessagesPlaceholder("history"),
                ("human", "下面是我的问题：{input}"),
            ]
        )
        self.chat_model = ChatTongyi(model=config.chat_model_name, api_key=config.dashscope_api_key)
        self.chain = self.__get_chain()

    def __get_chain(self):
        """
        获取一个问答链
        """
        retriever = self.vector_service.get_retriever()

        def format_document(docs: list[Document]):
            # return "\n".join([f"{d.page_content}\n" for d in documents])
            if not docs:
                return "无相关事项"
            formatted_str = ""
            for doc in docs:
                formatted_str += f"文档片段：{doc.page_content}\n文档元数据：{doc.metadata}"
            return formatted_str

        def format_for_retriever(value: dict) -> str:
            return value["input"]

        def format_for_prompt_template(value: dict):
            new_prompt_template = {}
            new_prompt_template["input"] = value["input"]["input"]
            new_prompt_template["context"] = value["context"]
            new_prompt_template["history"] = value["input"]["history"]
            return new_prompt_template

        chain = (
            {
                "input": RunnablePassthrough(),
                "context": RunnableLambda(format_for_retriever) | retriever | format_document,
                # "history": [None],
            } | RunnableLambda(format_for_prompt_template) | self.prompt_template | self.chat_model | StrOutputParser()
        )

        conversation_chain = RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key="input",
            history_messages_key="history"
        )
        return conversation_chain

if __name__ == "__main__":
    #session id配置
    session_config = {
        "configurable": {
            "session_id": "user_001"
        }
    }

    rag_service = RagService()
    print(rag_service.chain.invoke({"input": "我之前问过什么问题"}, session_config))