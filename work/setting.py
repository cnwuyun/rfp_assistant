import pandas as pd
import gradio as gr

# 我的共通
from common.llm_base import MyLLM
import common.llm_call as llm_call
from common.my_config import MyConfig
# from common.my_chroma import get_doc_collection

config = MyConfig()

# 取得Dao信息
from dao.llm_dao import LLMDao, LLM

llm_dao = LLMDao(config.rdb_path)




def update_config(doc_embedding_threshold, doc_embedding_top_k,
                  rerank_threshold, rerank_top_k):
    config.doc_embedding_threshold = doc_embedding_threshold
    config.doc_embedding_top_k = doc_embedding_top_k
    config.rerank_threshold = rerank_threshold
    config.rerank_top_k = rerank_top_k
    config.save_config()
    return "配置已保存！"
#
# def load_doc():
#     objects=doc_dao.get_all_knowledge_files()
#     if len(objects) == 0:
#         return None
#     columns = ["file_id", "file_name", "create_date"]
#
#     print("行数为：")
#     print(len(objects))
#
#     dict_list = [dict(zip(columns, row)) for row in objects]
#     df = pd.DataFrame(dict_list)
#     print(df.columns)
#
#     df.rename(columns={
#         "file_id": "ID",
#         "file_name": "文件名",
#         "create_date": "创建日期"
#     }, inplace=True)
#
#     return df
#
# def select_doc(evt: gr.SelectData, df: pd.DataFrame):
#     selected_index = evt.index[0]  # 获取选中行的索引
#     selected_row = df.iloc[selected_index]  # 获取选中行的所有数据
#     return selected_row['ID'],selected_row['文件名']
#
# def delete_doc(doc_id, file_name):
#     doc_dao.delete_knowledge_file(doc_id)
#     # delete_doc_data(file_name)
#     return "删除成功，文件ID为" + str(doc_id)
#
# # def delete_doc_data(file_name):
# #     collection = get_doc_collection()
# #
# #     collection.delete(
# #         where={"filename": file_name}
# #     )


def load_llm():
    objects = llm_dao.get_all_llms()

    if len(objects) == 0:
        return None
    df = pd.DataFrame.from_records([obj.__dict__ for obj in objects])
    print(df.columns)

    df.rename(columns={
        "llm_id": "ID",
        "model_name": "模型名",
        "api_key": "API_Key",
        "base_url": "Base_url"
    }, inplace=True)

    return df


def select_llm(evt: gr.SelectData, df: pd.DataFrame):
    selected_index = evt.index[0]  # 获取选中行的索引
    selected_row = df.iloc[selected_index]  # 获取选中行的所有数据
    return selected_row['ID']


def get_selected_llm_id():
    return llm_dao.get_selected_llm_id()


def use_llm(llm_id):
    llm_dao.set_selected_llm_id(llm_id)


def delete_llm(llm_id):
    llm_dao.delete_llm(llm_id)
    return "删除成功"


def save_model(model_name, api_key, base_url):
    llm = LLM()
    llm.model_name = model_name
    llm.api_key = api_key
    llm.base_url = base_url
    llm_dao.insert_llm(llm)
    return "保存成功"


def test_model(model_name, api_key, base_url, question):
    my_llm = MyLLM()
    model = my_llm.get_openai_llm(model_name, api_key, base_url)
    result = llm_call.test_llm(model, question)

    return result


# ------------------------------
def get_all_models():
    objects = llm_dao.get_all_llms()
    return [(obj.model_name, obj.llm_id) for obj in objects]

# 我想验证一下这些函数，帮我在main中生成测试代码

#
# if __name__ == "__main__":
#     # 测试load_llm
#     df = load_llm()
#     print(df)
