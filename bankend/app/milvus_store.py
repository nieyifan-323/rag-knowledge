from app.config import settings
from pymilvus import MilvusClient, DataType


class MilvusStore:
    def __init__(self):
        self.client=MilvusClient(
            url=settings.MILVUS_URL,
        )
        self.collection=settings.MILVUS_COLLECTION
        self.dim=settings.EMBEDDING_DIM   #向量维度
        self.create_collection()

    def create_collection(self):
        if self.client.has_collection(self.collection):
            print("Milvus 集合已经存在")
            return

        #不存在则创建
        schema=MilvusClient.create_schema(
            auto_id=True,
        )


        #添加字段
        schema.add_field("pk",DataType.INT64,is_primary=True)
        schema.add_field("vector",DataType.FLOAT_VECTOR,dim=self.dim)
        schema.add_field("text", DataType.VARCHAR,max_length=65535)
        schema.add_field("source", DataType.VARCHAR,max_length=512)
        schema.add_field("chunk_idx", DataType.INT64)
        schema.add_field("embed_model", DataType.VARCHAR,max_length=64)


        #索引参数
        index_params=self.client.prepare_index_params()
        index_params.add_index(
            field_name="vector"
        )

        #建表
        self.client.create_collection(
            collection_name=self.collection,
            schema=schema,
            index_params=index_params
        )

    #工具方法：查询集合里面一共有多少条向量数据
    def count(self):
        stats=self.client.get_collection_stats(self.collection)
        return int(stats.get("row_count",0))

    def insert_chunks(self,rows):
        if not rows:
            return 0

        #组装数据
        data=[
            {
                "vector":r["vector"],
                "text":r["text"][:60000],
                "source":r["source"][:500],
                "chunk_idx":int(r.get("chunk_idx",0)),
                "embed_model":settings.EMBEDDING_MODEL[:64]
            } for r in rows
        ]

        #批量写入(异步)
        self.client.insert(collection_name=self.collection, data=data)
        self.client.flush(collection_name=self.collection)  #强制刷新

        # print(data)
        return len(data)

    def search(self,query_vector,top_k:int=4,score_threshold:float=0.30):
        res=self.client.search(
            collection_name=self.collection,
            data=[query_vector],
            anns_field="vector",
            limit=top_k,
            output_fields=["text","source","chunk_idx"]
        )
        # print(res)
        hits=[]
        for hit in res[0]:
            #获取相似度
            score=float(hit["distance"])
            #阈值过滤，低于的当没找到，无需调用大模型,抑制幻觉的核心
            if score_threshold is not None and score < score_threshold:
                continue

            entity=hit.get("entity",{}) or {}
            hits.append({
                "score":round(score,4), #相似度保留4位小数
                "text":entity.get("text",""),
                "source":entity.get("source",""),
                "chunk_idx":entity.get("chunk_idx",0),
            })

        return hits


#工厂函数，导入的时候拿到一个 MilvusStore 实例。
def get_store():
    milvus_store = MilvusStore()
    return milvus_store

