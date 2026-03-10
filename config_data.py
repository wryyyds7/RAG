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