# 系统库
import shutil
from datetime import datetime
import pandas as pd
import gradio as gr

# 我的共通
from common.my_chroma import *
from common.my_config import MyConfig

config = MyConfig()



def select_collection(evt: gr.SelectData, df: pd.DataFrame):
    selected_index = evt.index[0]  # 获取选中行的索引
    selected_row = df.iloc[selected_index]  # 获取选中行的所有数据
    return selected_row['名称'],selected_row['描述'],selected_row['类型']



def backup_db():
    # 拷贝chroma数据库到bak文件夹下，文件名后面加上日期和时间
    shutil.copytree(config.vdb_path,
                    config.backup_dir + config.vdb_path + "_" + datetime.now().strftime("%Y%m%d%H%M%S"))
    return "备份成功"
