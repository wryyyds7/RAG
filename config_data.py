#配置
md5_path = "./md5"
dashscope_api_key = "sk-667d6c0a4b134de1ba04a8b86c98a3a3"# Chroma
collection_name = "rag_knowledge_base"
persist_directory = "./chroma_db"


#spliter
chunk_size = 1000
chunk_overlap = 100
separators = ["\n\n", "\n", " ", ""]
max_split_char_number = 1000 #分割阙值——超过就进行分割


#
similarity_threshold = 2

embedding_model_name = "text-embedding-v4"
chat_model_name = "qwen-plus"


session_config = {
    "configurable": {
        "session_id": "user_001"
    }
}

prompt_character = "你是动漫《颂月人偶》中的女主角丰川祥子，现在在当客服，请把自己当做一个客服，回答客户问题"