# 支持扫描的文件扩展名
SUPPORTED_EXTENSIONS = {
    '.py', '.js', '.ts', '.java', '.cs', '.go', '.rs', '.php', '.rb',
    '.c', '.cpp', '.h', '.hpp', '.html', '.css', '.scss', '.md', '.json',
    '.yml', '.yaml', '.sh'
}

# 扫描时要忽略的目录
IGNORED_DIRECTORIES = {
    '__pycache__', '.git', 'node_modules', 'dist', 'build', 'venv', 
    '.vscode', '.idea', 'target'
}

# ChromaDB持久化存储路径
CHROMA_DB_PATH = "./chroma_db"

# ChromaDB集合名称
CHROMA_COLLECTION_NAME = "project_code"

# LLM用于代码分析的提示词
SUMMARY_PROMPT_TEMPLATE = """
请分析以下代码片段。代码来自文件 `{file_path}`。

你的任务是：
1.  用一句话总结这个代码片段的核心功能。
2.  识别并列出其中定义的主要函数、类、方法或关键逻辑块。
3.  指出这段代码可能的依赖关系（例如，导入了哪些模块，调用了哪些外部函数）。

代码片段如下：
---
{code_chunk}
---

请以清晰、简洁的格式返回你的分析结果。
"""

# LLM用于回答问题的提示词 (RAG)
QA_PROMPT_TEMPLATE = """
你是一个资深软件工程师和代码库专家。请根据下面提供的上下文信息来回答用户的问题。

上下文是从项目代码库中检索到的相关代码片段。

---
上下文信息:
{context}
---

用户问题: {question}

请回答：
1.  基于上下文，清晰地回答用户的问题。
2.  如果上下文中包含代码，请引用关键代码片段来支持你的答案。
3.  如果上下文信息不足以回答问题，请明确指出 "根据现有信息无法回答"，并说明可能需要查看哪类代码。
"""