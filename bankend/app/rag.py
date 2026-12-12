from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.embedding import embed_texts, embed_query
from app.milvus_store import get_store
from langchain_core.prompts import ChatPromptTemplate
from app.llm import stream_chat

CHUNK_SIZE=500
CHUNK_OVERLAP=80

#系统提示词
SYSTEM_PROMPT = (
    "你是企业知识库问答助手，服务对象是公司内部员工。\n"
    "严格遵守以下规则：\n"
    "1. 只允许依据 <context> 中提供的资料回答问题，不得使用资料之外的知识；\n"
    "2. 如果资料不足以回答问题，必须明确回答“知识库中未找到相关内容”，严禁编造；\n"
    "3. 引用资料内容时，在句末用 [1]、[2] 标注对应的资料编号；\n"
    "4. 回答使用简体中文，条理清晰，能分点就分点。"
)

#构建提示词模板
PROMPT= ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        ("human", "{user_prompt}"),
    ]
)



# 文本切分
def split_text(text):
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        #重复数量
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？",";"," ",""]
    )

    return splitter.split_text(text)

def ingest_text(text:str, source:str):
    #文档切分
    chunks=split_text(text)
    if not chunks:
        return []
    #文档向量化
    vectors=embed_texts(chunks)
    #组装入库
    rows=[
        {"vector":v, "text":c, "source":source, "chunk_idx":i}
        for i,(c,v) in enumerate(zip(chunks,vectors)) # 标记索引(文本和向量配对)
    ]
    return get_store().insert_chunks(rows)


def answer_stream(question:str,top_k:int=4,score_threshold:float=0.30):
    """问题 -> 查询向量 -> Milvus相似度检索"""
    query_vector=embed_query(question)
    # print(query_vector)
    hits=get_store().search(query_vector,top_k=top_k,score_threshold=score_threshold)

    # print(hits)
    #分段流式输出结果
    yield {"type":"sources","sources":hits}

    if not hits:
        yield {
            "type":"token",
            "content":"知识库中没有找到相关答案"
        }
        return

    #构建上下文
    blocks=[]
    for i,h in enumerate(hits,start=1):
        block=(
            f"{i} 来源：{h['source']}(第{h['chunk_idx']}段，相似度{h['score']})"
            f"{h['text']}"
        )
        blocks.append(block)

    context="\n\n".join(blocks)

    #构建用户提示词
    user_prompt=(
        f"<context>\n{context or '(本次检索没有召回任何资料)'}\n</context>\n\n"
        f"问题：{question}\n\n"
        "请根据上述资料回答"
    )

    messages=PROMPT.format_messages(user_prompt=user_prompt)
    # print(messages)

    for piece in stream_chat(messages):
        yield {"type":"token","content":piece}
