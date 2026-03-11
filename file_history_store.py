# 长期会话记忆存储服务

#FileChatMessageHistory类的实现，思路为，基于文件存储会话记录，以session_id为文件名，不
#同session_id有不同文件存储消息

#继承BaseChatMessageHistory实现如下3个方法：
#·add_messages:同步模式，添加消息
#·messages:同步模式，获取消息
#·clear：同步模式，清除消息
import os,json
from typing import Sequence

from langchain_community.chat_models import ChatTongyi
from langchain_core.messages import message_to_dict, messages_to_dict, BaseMessage, messages_from_dict
from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableWithMessageHistory, RunnableLambda

#函数传入要求为会话ID(String)
#函数返回值为会话ID所对应的历史会话记录，即为BaseChatMessageHistory的子类
#BaseChatMessageHistory类专用于存放某个会话的历史记录
#InMemoryChatMessageHistory是官方自带的基于内存存放历史记录的类
#这个方法可以存放不同的历史会话记录（根据ID）
def get_history(session_id: str):
    return FileChatMessageHistory(session_id,"./chat_history")

class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, session_id: str, storage_path: str ):
        self.session_id = session_id
        self.storage_path = storage_path
        # 完整文件路径
        self.file_path = os.path.join(self.storage_path, f"{self.session_id}.json")
        # 确保文件夹存在
        #
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        # Sequence序列，类似于list、tuple
        all_messages = list(self.messages) # 已有的消息列表
        all_messages.extend(messages) # 新的和已有的融合成一个列表list

        # 将数据同步写入到本地文件
        # 类对象写入文件 -> 一堆二进制
        # 为方便，可以将BaseMessage消息转为字典（借助json模块以json字符串写入文件）
        # 官方message_to_dict: 单个消息对象（baseMessage类实例）-> 字典
        # 写法一
        # new_messages = []
        # for message in all_messages:
        #     d = message_to_dict(message)
        #     new_messages.append(d)

        # 写法二
        new_messages = [message_to_dict(message) for message in all_messages]
        # 将数据写入文件
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(new_messages, f, ensure_ascii=False)
    @property
    def messages(self) -> list[BaseMessage]:
        # 当前文件内：list[字典]
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                messages_data = json.load(f)
                return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

    def clear(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump([], f) # 写入空列表




def print_history(question):
    print(f"history: {question}\n ","="*50)
    return question


model =ChatTongyi(model="qwen-plus", api_key ="sk-667d6c0a4b134de1ba04a8b86c98a3a3")
chat_prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", "请和我聊聊天，回答简短一些，只用回答我就好，记得要根据历史记录来进行对话："),
        # ("system", "你是一个段子手，写地狱笑话的那种"),
        MessagesPlaceholder("history"),
        # ("human", "请帮我写一个“地狱笑话”")
        ("human", "请回答下面的问题：{input}")
    ]
)


# prompt_text = chat_prompt_template.invoke(input={"history":  history_data})
some_chain = chat_prompt_template | RunnableLambda(print_history) | model | StrOutputParser()
conversation_chain = RunnableWithMessageHistory(
    some_chain, #被附加历史记录的Runnable，通常为chain
    get_history, #获取指定会话ID的历史会话的函数,就是说，将这个ID作为主键，方便从数据库中获取该会话的记录
    input_messages_key="input", #声明用户输入消息在模版中的占位符
    history_messages_key="history" #声明历史消息在模版中的占位符
)

#获取指定会话ID的历史记录会话函数
chat_history_store = {} # 存放多个会话ID所对应的历史会话记录,key为ID,value为InMemoryChatMessageHistory实例




if __name__ == "__main__":
    # 创建会话ID
    # 固定格式，添加LangChain的配置，为当前程序配置所属的session_id
    session_config = {
        "configurable": {
            "session_id": "user_001"
        }
    }


    print(conversation_chain.invoke({"input": "我一共养了几只宠物？我之前问了什么问题？"}, session_config))



