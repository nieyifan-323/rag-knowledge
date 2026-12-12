from langchain_openai import ChatOpenAI
from app.config import settings

def get_llm():
    return ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL,
        temperature=0.2
    )


def stream_chat(messages):
    llm=get_llm()
    #调用大模型的流式输出
    for chunk in llm.stream(messages):
        content=chunk.content
        if content:
            yield content
