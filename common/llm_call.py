from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
import dashscope
from http import HTTPStatus
import os

from dotenv import load_dotenv, find_dotenv

_ = load_dotenv(find_dotenv())

# 我的共通
from common.llm_base import MyLLM

from common.my_config import MyConfig

config = MyConfig()
llm = MyLLM()

# 取得Dao信息
from dao.llm_dao import LLMDao, LLM

llm_dao = LLMDao(config.rdb_path)

# 重新排序模型
# https://help.aliyun.com/zh/model-studio/developer-reference/text-rerank-api?spm=a2c4g.11186623.0.0.7be21d1cwvGQaO

"""
dashscope.common.error.AuthenticationError: No api key provided. 
You can set by dashscope.api_key = your_api_key in code, 
or you can set it via environment variable DASHSCOPE_API_KEY= your_api_key. 
You can store your api key to a file, and use dashscope.api_key_file_path=api_key_file_path in code, 
or you can set api key file path via environment variable DASHSCOPE_API_KEY_FILE_PATH, 
You can call save_api_key to api_key_file_path or default path(~/.dashscope/api_key).

"""


def test_llm(model, question):
    prompt_str = question
    prompt = ChatPromptTemplate.from_template(prompt_str)
    output_parser = StrOutputParser()

    chain = prompt | model | output_parser

    result = chain.invoke({})
    return result




# def text_rerank(query, doc_list):
#     return None
#
def text_rerank(query, doc_list,rerank_top_k):
    dashscope.api_key = os.environ["DASHSCOPE_API_KEY"]
    resp = dashscope.TextReRank.call(
        model=dashscope.TextReRank.Models.gte_rerank,
        query=query,
        documents=doc_list,
        top_n=rerank_top_k,
        return_documents=True,
    )
    if resp.status_code == HTTPStatus.OK:
        print(resp)
    else:
        print(resp)
    return resp.output.results


def get_selected_llm():
    selected_llm = llm_dao.get_llm_by_id(llm_dao.get_selected_llm_id())
    model = llm.get_openai_llm(selected_llm.model_name, selected_llm.api_key, selected_llm.base_url)
    return model




def generate_answer_by_context(question, reference):
    model = get_selected_llm()
    prompt_str = f"""
            コンテキスト:
            {reference}
            質問:
            {question}
            タスク:
            - コンテキストに基づいて質問への回答を作成してください。
            - 回答は簡潔かつ明確にしてください。
            """
    prompt = ChatPromptTemplate.from_template(prompt_str)
    output_parser = StrOutputParser()

    chain = prompt | model | output_parser

    result = chain.invoke({})
    return result

def get_answer_from_selected_llm(model, question):
    prompt_str = question
    prompt = ChatPromptTemplate.from_messages(prompt_str)
    output_parser = StrOutputParser()

    chain = prompt | model | output_parser

    result = chain.invoke({})
    return result
def get_answer_from_llm(question):
    model = get_selected_llm()

    prompt_str = question
    prompt = ChatPromptTemplate.from_messages(prompt_str)
    output_parser = StrOutputParser()

    chain = prompt | model | output_parser

    result = chain.invoke({})
    return result

def translate_jp_to_zh(text):
    model = get_selected_llm()
    prompt_str = f"""
用户输入的内容是oracle客户询问的关于oracle scm cloud的问题或者回答。
把输入的日文内容翻译成中文，不用解释，只做翻译。
        用户问题是:
        {text}
        """
    prompt = ChatPromptTemplate.from_template(prompt_str)
    output_parser = StrOutputParser()

    chain = prompt | model | output_parser

    result = chain.invoke({})
    return result