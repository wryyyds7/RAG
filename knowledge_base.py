# 知识库更新服务
# 先解决MD5校验的方法
import os
from validators import length
from datetime import datetime
import config_data as config
import hashlib
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config_data import dashscope_api_key


def check_md5(md5_str: str):
    """
    检测传入的md5字符串是否已经被处理过了
    True表示已经处理，False表示未处理
    """
    if not os.path.exists(config.md5_path):
        #没处理过
        open(config.md5_path,"w",encoding="utf-8")
        return False
    else:
        for line in open(config.md5_path,"r",encoding="utf-8"):
            line = line.strip() # 去掉换行符、空格符号等等
            # print( line +"     "+md5_str)
            if line == md5_str:
                # 已经处理过
                return True
        return  False
def save_md5(md5_str: str):
    """将传入的字符串转换为md5字符申"""
    with open(config.md5_path, 'a', encoding="utf-8") as f:
        f.write(md5_str+"\n")

    pass

def get_string_md5(input_str: str, encoding="utf-8"):
    """将传入的字符串转为md5字符串"""
    #将字符串转换为 bytes字节数组
    str_bytes = input_str.encode(encoding=encoding)

    #创建md5对象
    md5_obj = hashlib.md5() #得到md5
    md5_obj.update(str_bytes) #更新内容（传入即将要转换的字节数组）
    md5_hex = md5_obj.hexdigest() #得到md5字符串
    return md5_hex


class KnowledgeBaseService(object):
    def __init__(self):
        # 若文件夹不存在，则创建，不然就跳过
        os.makedirs(config.persist_directory, exist_ok=True)
        self.chroma = Chroma(
            collection_name = config.collection_name, # 向量库名称
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4",dashscope_api_key=config.dashscope_api_key),
            persist_directory=config.persist_directory, # 向量库的持久化目录
        ) #向量存储的实例Chrome向量库对象
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size, #分割快的最大长度
            chunk_overlap=config.chunk_overlap, #分割快之间的重叠长度
            separators=config.separators,# 文本分割的分隔符
            length_function=len,# 文本长度计算器
        ) #文本分割器

    def upload_by_str(self, data: str, filename):
        """将传入的字符串，进行向量化，存入向量数据库中"""
        # 先得到传入字符串的MD5值
        md5_hex = get_string_md5(data)
        # print(md5_hex)
        if check_md5(md5_hex):

            return "已存在——跳过"
        if len(data) > config.max_split_char_number:
            knowledge_chunks: list[str] = self.spliter.split_text(data)
        else:
            knowledge_chunks = [data] #都是列表

        metadata = {
            "source": filename,
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator": "隔壁老王"
        }

        self.chroma.add_texts( #加载内容到向量库中
            knowledge_chunks,
            metadatas=[metadata for _ in knowledge_chunks]  #为每个knowledges_chunks提供相同的 metadata
        )
        save_md5(md5_hex)
        return "上传向量库成功"
if __name__ == "__main__":
    kb_service = KnowledgeBaseService()
    print(kb_service.upload_by_str("这是asdfsffghjgk一个测试", "test.txt"))