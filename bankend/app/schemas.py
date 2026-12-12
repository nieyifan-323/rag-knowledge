from pydantic import BaseModel,Field

#定义接口入参
class IngestRequest(BaseModel):
    """文档入库请求"""
    source:str = Field(default="", description="来源文件名")
    content:str = Field(default="", description="文档内容")

class ChatRequest(BaseModel):
    """问答请求"""
    question:str = Field(min_length=1,max_length=2000,description="用户问题")
    top_k:int = Field(default=4,ge=1,le=20,description="召回片段数量")
    score_threshold:float = Field(default=0.30,ge=0.0,le=0.9,description="相似度阈值")
