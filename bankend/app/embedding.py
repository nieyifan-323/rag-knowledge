from langchain_openai import OpenAIEmbeddings
from app.config import settings

def get_embedding():
    #创建embedding客户端
    return OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.EMBEDDING_API_KEY,
        base_url=settings.EMBEDDING_BASE_URL,
        dimensions=settings.EMBEDDING_DIM,
        timeout=60.0,
        model_kwargs={"encoding_format":"float"} #返回格式
    )

def embed_texts(texts):
    #将文本转成向量
    if not texts:
        return []

    client=get_embedding()
    vectors=client.embed_documents(texts)

    # print(vectors)

    #判断向量化后的数量和维度是否一致
    if len(vectors)!=len(texts):
        raise ValueError(f"向量化后的数量不一致: 提交{len(texts)}条文本，返回{len(vectors)}向量")

    dim=len(vectors[0])
    if dim != settings.EMBEDDING_DIM:
        raise ValueError(f"向量化后的维度不一致: 提交的文本维度为{dim}，配置的维度为{settings.EMBEDDING_DIM}")

    return vectors

#问题向量化
def embed_query(question):
    return get_embedding().embed_query(question.strip())
