import pandas as pd
import os
from uuid import uuid4
from datetime import datetime
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_community.document_loaders import PyPDFLoader

# 共通设定
from common.my_config import MyConfig
from common.my_chroma import *

config = MyConfig()


def read_file(file):
    if file.name.endswith('.xlsx'):
        return read_excel(file)
    elif file.name.endswith('.pdf'):
        return read_pdf(file)
    elif file.name.endswith('.md'):
        return read_markdown(file)
    else:
        gr.Warning("不支持的文件格式")
        return "", ""


# def get_file_list(files):
#     file_list = [file.name for file in files]
#     file_list.append("ALL")
#     return file_list

def read_markdown(file):
    # 读取markdown文件
    with open(file, 'r', encoding='utf-8') as f:
        markdown = f.read()
    return markdown, "读取成功"


def read_excel(file):
    df = pd.read_excel(file)
    # 取得df的行数

    markdown_lines = []

    for _, row in df.iterrows():
        for col, value in zip(df.columns, row):
            markdown_lines.append(f"**{col}**: {value}")
        # 如果当前行不是最后一
        markdown_lines.append("@@@")  # 空行

    # 删除markdown_lines的最后一样
    markdown_lines.pop()

    result = "读取行数：" + str(df.shape[0])
    return "\n".join(markdown_lines), result


def read_pdf(file):
    loader = PyPDFLoader(file)
    documents = loader.load()
    text = "\n\n".join([doc.page_content for doc in documents])
    return text, "读取成功"


def split_text_by_size(text, chunk_size, chunk_overlap):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        is_separator_regex=False,
    )
    splits = text_splitter.create_documents([text])
    df = pd.DataFrame([text.page_content.rstrip() for text in splits], columns=["分段结果"])
    splits_result = "切片数为：" + str(len(splits))
    return df, splits_result


def split_text_by_flag(text):
    # 在text中，每个@@@字符串之前进行分割，形成列表
    items = text.split("@@@")

    # #在空行处进行切割，做成列表
    # texts = text.split("\n\n")
    # 使用pandas进行数据处理
    df = pd.DataFrame({"分段结果": items})
    result = "切片数为：" + str(len(df))

    return df, result


def split_markdown(text):
    # headers_to_split_on = [
    #     ("#", "Header 1"),
    #     ("##", "Header 2"),
    #     ("###", "Header 3"),
    # ]
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
    ]

    markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on, strip_headers=False)
    splits = markdown_splitter.split_text(text)
    splits_clean = []
    for text in splits:
        text = text.page_content.rstrip()
        # 如果text的行数大于1
        if text.count("\n") > 1:
            splits_clean.append(text)

    df = pd.DataFrame(splits_clean, columns=["分段结果"])
    splits_result = "切片数为：" + str(len(splits_clean))
    return df, splits_result


def get_file_name(file):
    if not file:
        return ""
    file_all_name = file.name
    file_name = os.path.basename(file_all_name)
    return file_name


def save_to_vector_db(df, file_name, collection_name):
    collection = get_collection(collection_name)
    now = datetime.now()
    date_str = now.strftime('%Y-%m-%d')

    # file_all_name = file.name
    # file_name = os.path.basename(file_all_name)

    for index, row in df.iterrows():
        page_content = row["分段结果"]

        metadata = {
            "comment": "",
            "filename": file_name,
            "create_date": date_str
        }
        uuid = str(uuid4())
        print("行号：", index)
        collection.add(documents=[page_content], metadatas=[metadata], ids=[uuid])

    # knowledge_file_dao.insert_knowledge_file(file_name)
    print("保存成功！")
    return "保存成功！"
