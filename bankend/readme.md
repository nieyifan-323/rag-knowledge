# RAG 知识库后端
基于 Milvus + LLM 的检索增强生成后端服务

## 项目简介
实现文档向量化入库、向量检索、大模型问答，提供 RAG 对话接口。

## 项目结构
```
bankend/
├── app/
│   ├── __init__.py
│   ├── config.py        # 配置读取
│   ├── embedding.py     # 向量化
│   ├── llm.py           # 大模型调用
│   ├── milvus_store.py  # Milvus 向量库操作
│   ├── rag.py           # RAG 核心逻辑
│   ├── schemas.py       # Pydantic 请求响应模型
│   └── main.py          # 服务入口
├── .env                 # 本地密钥配置（不上传）
├── env.example          # 配置模板，提交到仓库
├── .gitignore
└── requirements.txt     # 依赖清单
```

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境变量
Windows：
```bash
copy env.example .env
```
Linux / Mac：
```bash
cp env.example .env
```
打开 `.env` 文件，填入对应的密钥和服务地址。

### 3. 启动服务
```bash
python app/main.py
```


