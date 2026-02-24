# 系统包
import numpy as np
import pandas as pd
import gradio as gr
from datetime import datetime
# 我的共通
from common.my_chroma import *
from common.llm_call import text_rerank, generate_answer_by_context, translate_jp_to_zh
from common.my_config import MyConfig

config = MyConfig()
log = config.get_logging()

# DAO
from common.llm_call import get_answer_from_llm


def get_file_list(df):
    file_list = df["文件名"].unique().tolist()
    file_list.append("ALL")
    ret = gr.Dropdown(label="文件名查询", allow_custom_value=True, choices=file_list, value=file_list[0])
    return ret


# def use_collection(collection_name):
#     file_list = knowledge_file_dao.get_knowledge_files_by_collection_name(collection_name)
#     if len(file_list) == 0:
#         return ["ALL"]
#
#     columns = ["file_id", "file_name", "create_date"]
#     dict_list = [dict(zip(columns, row)) for row in file_list]
#
#     # Extract file names from the list of dictionaries
#     name_list = [item["file_name"] for item in dict_list]
#     name_list.append("ALL")
#     file_input = gr.Dropdown(label="文件（可选）",
#                              choices=name_list, value="ALL", allow_custom_value=True)
#     return file_input


# def doc_load_filename_dropdown():
#     file_list = knowledge_file_dao.get_all_knowledge_files()
#     if len(file_list) == 0:
#         return ["ALL"]
#
#     columns = ["file_id", "file_name", "create_date"]
#     dict_list = [dict(zip(columns, row)) for row in file_list]
#
#     # Extract file names from the list of dictionaries
#     name_list = [item["file_name"] for item in dict_list]
#     name_list.append("ALL")
#     return name_list

def detete_file_data(collection_name, filename):
    collection = get_collection(collection_name)
    collection.delete(where={"filename": {"$eq": filename}})
    return "删除成功"


def get_selected_collection_name(knowledge_type=None):
    name_list = load_collection_name_list(knowledge_type)
    return name_list[0]


def doc_load_all_knowledge(collection_name):
    log.info("加载所有数据。")
    collection = get_collection(collection_name)

    results = collection.get()

    if results is not None:
        ids = results["ids"]
        filenames = [metadata["filename"] for metadata in results["metadatas"]]

        # documents = results["documents"]
        # splits = [doc for doc in documents]
        splits = results["documents"]
        df = pd.DataFrame(
            {
                "ID": ids,
                "文件名": filenames,
                "分段内容": splits,

            }
        )
        ui_df = gr.DataFrame(label="搜索结果", wrap=True, value=df, column_widths=[10, 5, 30])
        row_count = len(ids)
        msg = "数据件数是" + str(row_count)
        log.info(msg)
        return ui_df, msg


def doc_normal_search_knowledge(collection_name, filename="ALL", keyword=""):
    log.info("关键字搜索。")
    collection = get_collection(collection_name)

    if filename != "ALL":

        where_str = {
            "filename": {
                "$eq": filename
            }
        }
    else:
        where_str = None

    if keyword == "":
        where_document_str = None
    else:
        where_document_str = {
            "$contains": keyword
        }

    results = collection.get(where=where_str, where_document=where_document_str)

    if results is not None:
        ids = results["ids"]
        metadatas = results["metadatas"]
        filenames = [meta["filename"] for meta in metadatas]

        # documents = results["documents"]
        splits = results["documents"]

        df = pd.DataFrame(
            {
                "ID": ids,
                "文件名": filenames,
                "分段内容": splits,

            }
        )
        ui_df = gr.DataFrame(label="搜索结果", wrap=True, value=df, column_widths=[10, 5, 30])
        # 取得行数
        row_count = len(ids)
        msg="数据件数是" + str(row_count)
        log.info(msg)
        return ui_df, msg


def doc_semantic_search(collection_name, query="", filename="ALL", keyword="", embedding_threshold=None, top_k=None):
    collection = get_collection(collection_name)

    if not top_k:
        top_k = config.get_embedding_top_k()
    if not embedding_threshold:
        embedding_threshold = config.get_embedding_threshold()

    if query == "":
        query_str = None
    else:
        query_str = [query]

    if filename == "ALL":
        where_str = None
    else:
        where_str = {
            "filename": {
                "$eq": filename
            }
        }

    if keyword == "":
        where_document_str = None
    else:
        where_document_str = {
            "$contains": keyword
        }

    results = collection.query(
        query_texts=query_str,
        n_results=top_k,
        where=where_str,
        where_document=where_document_str
    )

    if results is None:
        return None
    else:
        ids = results["ids"][0]
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]
        print("取得数据条数：" + str(len(distances)))

        ids_copy = []
        documents_copy = []
        metadatas_copy = []
        distances_copy = []

        for i in range(len(distances)):
            if distances[i] < embedding_threshold:
                ids_copy.append(ids[i])
                documents_copy.append(documents[i])
                metadatas_copy.append(metadatas[i])
                distances_copy.append(distances[i])

        ids = ids_copy
        documents = documents_copy
        metadatas = metadatas_copy
        distances = distances_copy

        return {
            "ids": ids,
            "documents": documents,
            "metadatas": metadatas,
            "distances": distances}


def doc_semantic_search_for_ui(collection_name, query="", filename="ALL", keyword="", embedding_threshold=None,
                               embedding_top_k=None):
    # 把query作为log进行输出，包含日期，时间，问题
    # now = datetime.now()
    # now_str = now.strftime('%Y-%m-%d %H:%M:%S')
    # with open('query_log.txt', 'a') as f:
    #     f.write(now_str + ' ' + query + '\n')
    log.info("用户查询问题是："+query + '\n 查询数据集是：'+collection_name)

    results = doc_semantic_search(collection_name, query, filename, keyword, embedding_threshold, embedding_top_k)
    if results is None:
        return None, "没有找到结果"
    else:
        ids = results["ids"]
        metadatas = results["metadatas"]
        splits = results["documents"]
        distances = results["distances"]

        df = pd.DataFrame(
            {
                "ID": ids,
                "文件名": [meta["filename"] for meta in metadatas],
                "分段内容": splits,
                "向量距离": distances,
            }
        )
        ui_df = gr.DataFrame(label="搜索结果", wrap=True, value=df, column_widths=[10, 5, 30, 5])
        return ui_df, "处理成功"


def rerank_knowledge(query, docs, rerank_threshold, rerank_top_k):
    rerank_result = text_rerank(query, docs, rerank_top_k)

    rerank_score = []
    rerank_doc = []
    rerank_index = []

    for i in range(len(rerank_result)):
        if rerank_result[i].relevance_score >= rerank_threshold:
            rerank_index.append(rerank_result[i]["index"])
            rerank_score.append(rerank_result[i].relevance_score)
            rerank_doc.append(rerank_result[i]["document"]["text"])
    return {
        "rerank_index": rerank_index,
        "score": rerank_score,
        "doc": rerank_doc
    }


def doc_rerank_knowledge_for_ui(query, ui_df, rerank_threshold, rerank_top_k):
    docs = ui_df["分段内容"].tolist()
    result = rerank_knowledge(query, docs, rerank_threshold, rerank_top_k)

    rerank_df = pd.DataFrame({"rerank_index": result["rerank_index"],
                              "doc": result["doc"],
                              "score": result["score"]})
    ui_df["语义相似度"] = np.nan

    for index, row in rerank_df.iterrows():
        rerank_index = row["rerank_index"]
        score = row["score"]
        ui_df.loc[rerank_index, '语义相似度'] = score

    ui_df = ui_df.dropna(subset=["语义相似度"])

    # ui_df = ui_df[ui_df["语义相似度"] > rerank_threshold]

    ui_df_return = gr.DataFrame(label="搜索结果", wrap=True, value=ui_df,
                                column_widths=[10, 5, 30, 5, 5])
    return ui_df_return, "处理成功"


def doc_df_search_result_select(evt: gr.SelectData, df: pd.DataFrame, collection_name):
    selected_index = evt.index[0]  # 获取选中行的索引
    selected_row = df.iloc[selected_index]  # 获取选中行的所有数据
    k_id = selected_row['ID']

    collection = get_collection(collection_name)

    results = collection.get(ids=[k_id])
    if results is not None:

        content = results["documents"][0]
        metadata = results["metadatas"][0]
        filename = metadata["filename"]
        create_date = metadata["create_date"]

        return k_id, content, filename, create_date
    else:
        return None


def doc_delete_search_result(select_id, df):
    if select_id is None:  # 如果
        return None, "请选择要删除的行"  # select_id
    df = df[df['ID'] != select_id]

    return df, "删除成功"


def doc_update_knowledge(collection_name, row_id, row_content):
    collection = get_collection(collection_name)

    results = collection.get(ids=[row_id])

    if len(results["metadatas"]) != 0:

        metadata = results["metadatas"][0]

        page_content = row_content
    else:
        return "没有找到结果"

    metadata = {
        "comment": metadata["comment"],
        "filename": metadata["filename"],
        "create_date": metadata["create_date"]
    }

    collection.update(ids=[row_id], documents=[page_content], metadatas=[metadata])
    return "更新成功"


def doc_delete_knowledge(collection_name, row_id):
    collection = get_collection(collection_name)
    collection.delete(ids=[row_id])
    return "删除成功"


def generate_answer_from_list(df, query):
    if df is None:
        return "没有生成成功。"
    else:
        docs = df["分段内容"].tolist()
        result = generate_answer_by_context(query, docs)
        return result


def doc_generate_answer_by_llm(question):
    prompt = """
    Oracle SCM Cloudに関する質問を回答しています。
    質問の内容は：
    """
    result = get_answer_from_llm(prompt + question)
    return result


def translate_to_zh(question, answer):
    result = translate_jp_to_zh("# 質問：" + question + "/n # 回答：" + answer)
    return result


def translate_content_to_english(content):
    prompt = f"""
    Please translate the following japanese content into english,only translate,do not explain, do not add anything
    content:{content}
    """
    result = get_answer_from_llm(prompt)
    return result


def translate_content_to_zh(content):
    prompt = "把内容翻译成中文。不用解释，只做翻译。内容是：" + content
    result = get_answer_from_llm(prompt)
    return result


def translate_content_to_jp(content):
    prompt = f"""
    Please translate the following content into Japanese:
    content:{content}
    comment:only translate, do not answer, do not explain, do not add anything
    """
    result = get_answer_from_llm(prompt)
    return result


def doc_answer_by_rag(collection_name, query="", filename="ALL", keyword="", embedding_threshold=None,
                      embedding_top_k=None,
                      rerank_threshold=None, rerank_top_k=None):
    log.info("用户查询问题是："+query + '\n 查询数据集是：'+collection_name)


    results = doc_semantic_search(collection_name, query, filename, keyword, embedding_threshold, embedding_top_k)
    if results is None:
        return None, "没有找到结果"
    else:
        ids = results["ids"]
        metadatas = results["metadatas"]
        splits = results["documents"]
        distances = results["distances"]

        ui_df = pd.DataFrame(
            {
                "ID": ids,
                "文件名": [meta["filename"] for meta in metadatas],
                "分段内容": splits,
                "向量距离": distances,
            }
        )
        # ui_df = gr.DataFrame(label="搜索结果", wrap=True, value=df, column_widths=[10, 5, 30, 5])

        splits1 = ui_df["分段内容"].tolist()
        result = rerank_knowledge(query, splits1, rerank_threshold, rerank_top_k)

        rerank_df = pd.DataFrame({"rerank_index": result["rerank_index"],
                                  "doc": result["doc"],
                                  "score": result["score"]})

        ui_df["语义相似度"] = np.nan

        for index, row in rerank_df.iterrows():
            rerank_index = row["rerank_index"]
            score = row["score"]
            ui_df.loc[rerank_index, '语义相似度'] = score

        ui_df = ui_df.dropna(subset=["语义相似度"])

        # ui_df = ui_df[ui_df["语义相似度"] > rerank_threshold]

        ui_df_return = gr.DataFrame(label="搜索结果", wrap=True, value=ui_df,
                                    column_widths=[10, 5, 30, 5, 5])
        if ui_df is None:
            return None, "没有找到参考信息。"
        else:
            splits2 = ui_df["分段内容"].tolist()
            answer_result = generate_answer_by_context(query, splits2)

            return ui_df_return, answer_result

# def doc_load_collection_dropdown():
#     return load_collection_name_list()
