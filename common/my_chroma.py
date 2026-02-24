import os
import chromadb
import chromadb.utils.embedding_functions as embedding_functions
from datetime import datetime
from chromadb.api.models.Collection import Collection
from common.my_config import MyConfig
import pandas as pd
import gradio as gr

config = MyConfig()
from common.baai_embedding import BAAIEmbeddingFunction

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_base=config.embedding_api_base,
    api_key=config.embedding_api_key,
    model_name=config.embedding_model_name
)


# 添加baai_ef定义
# baai_ef = BAAIEmbeddingFunction()

# def get_doc_collection() -> Collection:
#     return _get_collection(collection_name=config.doc_collection_name)
#
# def get_rfp_collection() -> Collection:
#     return _get_collection(collection_name=config.rfp_collection_name)


def get_chroma_client():
    vdb_path = config.vdb_path
    client = chromadb.PersistentClient(path=vdb_path)
    return client


def get_collection(collection_name) -> Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(name=collection_name, embedding_function=openai_ef)


def load_all_collection_detail():
    client = get_chroma_client()
    collections = client.list_collections()
    # 把collections转换成list，放到dataframe中
    name_list = [obj.name for obj in collections]
    # created_list = [obj.metadata["created"] for obj in collections]
    # created_list=None
    comments_list = [obj.metadata["desc"] for obj in collections]
    # comments_list = None
    type_list = [obj.metadata["type"] for obj in collections]
    # type_list = None

    df = pd.DataFrame(
        {
            "名称": name_list,
            "描述": comments_list,
            "类型": type_list,
        }
    )
    return df

def copy_collection(collection_name):
    client = get_chroma_client()
    collection = client.get_or_create_collection(name=collection_name, embedding_function=openai_ef)
    return


def load_collection_name_list(knowledge_type=None):
    client = get_chroma_client()
    collections = client.list_collections()
    # 把collections转换成list，obj.metadata["type"]为aaa的，放到dataframe中
    # name_list = [obj.name for obj in collections if obj.metadata["type"] == "aaa"]

    if knowledge_type == config.knowledge_type_rfp:
        name_list = [obj.name for obj in collections if obj.metadata["type"] == config.knowledge_type_rfp]
    elif knowledge_type == config.knowledge_type_pdf:
        name_list = [obj.name for obj in collections if obj.metadata["type"] == config.knowledge_type_pdf]
    else:
        name_list = [obj.name for obj in collections]

    return name_list


def change_collection_name_list(knowledge_type=None):
    name_list = load_collection_name_list(knowledge_type)
    ret = gr.Dropdown(label="选择知识库", choices=name_list, value=name_list[0],
                      allow_custom_value=True)
    return ret


def add_collection(collection_name, collection_desc, collection_type):
    client = get_chroma_client()
    client.create_collection(
        name=collection_name,
        embedding_function=openai_ef,
        metadata={
            "desc": collection_desc,
            "type": collection_type,
        }
    )
    df = load_all_collection_detail()
    return df, "创建成功"


def update_collection(collection_name, collection_desc, collection_type):
    collection = get_collection(collection_name)
    collection.modify(
        name=collection_name,
        metadata={
            "desc": collection_desc,
            "type": collection_type
        }
    )
    df = load_all_collection_detail()
    return df, "更新成功"


def delete_collection(collection_name):
    # pass
    client = get_chroma_client()
    client.delete_collection(name=collection_name)
    result = "删除成功"
    df = load_all_collection_detail()
    return df, result


def export_collection(collection_name):
    collection = get_collection(collection_name)
    results = collection.get()

    if results is not None:
        comments = [doc["comment"] for doc in results["metadatas"]]
        filenames = [doc["filename"] for doc in results["metadatas"]]
        create_dates = [doc["create_date"] for doc in results["metadatas"]]
        split_contents = results["documents"]

        df = pd.DataFrame(
            {
                "文件名": filenames,
                "备注": comments,
                "创建日期": create_dates,
                "文本内容": split_contents
            }
        )

        file_name = "knowledge_doc_data" + "_" + datetime.now().strftime("%Y%m%d%H%M%S") + ".xlsx"
        df.to_excel(config.export_dir + file_name, index=False)
        return "导出成功，文件名：" + file_name
