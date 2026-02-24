# 页面函数
import gradio as gr

# 共通设定
from common.my_config import MyConfig

config = MyConfig()

from ui.ui_add_doc import *
from ui.ui_maintenance import *
from ui.ui_setting import *
from ui.ui_query import *

# 构建 Gradio 界面
with gr.Blocks(title="SCM RFP问答助手") as demo:
    gr.Markdown("# SCM RFP问答助手")
    with gr.Tab("问答"):
        ui_query()

    with gr.Tab("知识添加"):
        ui_add_doc()

    with gr.Tab("知识库维护"):
        ui_maintenance()

    with gr.Tab("设定"):
        ui_setting()
# 在main方法中调用demo
if __name__ == "__main__":
    # 启动 Gradio 界面,用户登录需要输入用户名和密码,发不到端口7866
    # demo.launch(auth=("admin", "admin"), server_port=7866)
    demo.launch()

