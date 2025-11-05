import os
import chromadb
from tqdm import tqdm
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path('.env'))

from langchain_text_splitters import RecursiveCharacterTextSplitter
from gen_ai_hub.proxy.langchain.init_models import init_llm
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from . import config

class CodebaseModel:
    def __init__(self, db_path=config.CHROMA_DB_PATH, collection_name=config.CHROMA_COLLECTION_NAME):
        # 初始化LLM
        self.llm = init_llm(temperature=0.1, model_name="gpt-4o", max_tokens=4096) # 或 "gpt-3.5-turbo"

        # 初始化ChromaDB客户端
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        self.collection = self.chroma_client.get_or_create_collection(name=collection_name)

        # 初始化文本分割器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,
            chunk_overlap=200,
            length_function=len,
        )

    def _get_files_to_scan(self, project_path):
        """递归扫描项目目录，返回符合条件的文件列表"""
        scannable_files = []
        for root, dirs, files in os.walk(project_path):
            # 过滤掉需要忽略的目录
            dirs[:] = [d for d in dirs if d not in config.IGNORED_DIRECTORIES]
            
            for file in files:
                if any(file.endswith(ext) for ext in config.SUPPORTED_EXTENSIONS):
                    scannable_files.append(os.path.join(root, file))
        return scannable_files

    def scan_and_embed_project(self, project_path):
        """
        扫描整个项目，解析文件，生成摘要，并存入ChromaDB。
        """
        files = self._get_files_to_scan(project_path)
        if not files:
            print("没有找到可扫描的文件。")
            return

        documents = []
        metadatas = []
        ids = []

        print(f"正在扫描 {len(files)} 个文件...")
        for file_path in tqdm(files, desc="扫描文件"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 分割代码文件为小块
                chunks = self.text_splitter.split_text(content)
                
                for i, chunk in enumerate(chunks):
                    # 使用LLM为每个代码块生成摘要
                    summary_prompt = PromptTemplate.from_template(config.SUMMARY_PROMPT_TEMPLATE)
                    summary_chain = summary_prompt | self.llm | StrOutputParser()
                    summary = summary_chain.invoke({"file_path": file_path, "code_chunk": chunk})
                    
                    # 准备存入ChromaDB的数据
                    doc_content = f"文件路径: {file_path}\n\n代码摘要:\n{summary}\n\n原始代码片段:\n{chunk}"
                    documents.append(doc_content)
                    
                    metadatas.append({"source": file_path, "chunk_id": i})
                    ids.append(f"{file_path}_{i}")

            except Exception as e:
                print(f"\n处理文件 {file_path} 时出错: {e}")

        if documents:
            print(f"正在将 {len(documents)} 个文档片段存入ChromaDB...")
            # 分批次添加以防止请求过大
            batch_size = 100
            for i in tqdm(range(0, len(documents), batch_size), desc="存入数据库"):
                self.collection.add(
                    ids=ids[i:i+batch_size],
                    documents=documents[i:i+batch_size],
                    metadatas=metadatas[i:i+batch_size]
                )
            print("项目扫描和嵌入完成！")

    def query_codebase(self, question: str, n_results: int = 5):
        """
        根据用户问题查询ChromaDB，并使用LLM生成答案 (RAG流程)
        """
        # 1. 检索 (Retrieve)
        print("正在从知识库中检索相关信息...")
        retrieved_results = self.collection.query(
            query_texts=[question],
            n_results=n_results
        )

        docs = retrieved_results.get("documents", [])
        if not docs or not docs[0]:
            return "No relevant documents found from the knowledge base."

        # 格式化上下文
        context = "\n\n---\n\n".join(docs[0])

        # 2. 增强并生成 (Augment & Generate)
        print("正在生成答案...")
        qa_prompt = PromptTemplate.from_template(config.QA_PROMPT_TEMPLATE)
        
        rag_chain = (
            {"context": RunnablePassthrough(), "question": RunnablePassthrough()}
            | qa_prompt
            | self.llm
            | StrOutputParser()
        )
        
        # 将问题和上下文传递给chain
        # 注意: LangChain的RunnablePassthrough需要字典形式的输入
        inputs = {"context": context, "question": question}
        answer = rag_chain.invoke(inputs)

        return answer
