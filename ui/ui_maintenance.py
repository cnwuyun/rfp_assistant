# 页面函数
import gradio as gr

from work.maintenance import *

# from work.doc_query import *

# 共通设定
from common.my_config import MyConfig

config = MyConfig()


def ui_maintenance():
    with gr.Blocks():
        with gr.Tab("知识库管理"):
            with gr.Row():
                df_collection = gr.DataFrame(label="知识库列表",
                                             headers=["名称", "描述", "类型"], value=load_all_collection_detail(),
                                             interactive=False)

            with gr.Row():
                selected_collection_name = gr.Textbox(label="当前知识库名称")
                selected_collection_desc = gr.Textbox(label="当前知识库描述", interactive=True)
                selected_collection_type = gr.Radio(label="知识库类型",
                                                    choices=[config.knowledge_type_rfp, config.knowledge_type_pdf],
                                                    value=config.knowledge_type_rfp, interactive=True)
            with gr.Row():
                export_collection_button = gr.Button("导出知识库")
                update_collection_button = gr.Button("更新知识库")
                delete_collection_button = gr.Button("删除知识库")
                refresh_collection_list_button = gr.Button("刷新知识库列表")

            with gr.Accordion("添加知识库", open=False):
                with gr.Row():
                    collection_name_input = gr.Textbox(label="知识库名称")
                    collection_desc_input = gr.Textbox(label="知识库描述")
                    collection_type_input = gr.Radio(label="知识库类型", choices=[config.knowledge_type_rfp, config.knowledge_type_pdf],
                                                     value=config.knowledge_type_rfp)
                with gr.Row():
                    add_collection_button = gr.Button("添加知识库")

            with gr.Row():
                maintenance_result_text2 = gr.Textbox(label="处理结果")

            refresh_collection_list_button.click(
                load_all_collection_detail,
                inputs=[],
                outputs=[df_collection],
            )
            update_collection_button.click(
                update_collection,
                inputs=[selected_collection_name, selected_collection_desc, selected_collection_type],
                outputs=[df_collection, maintenance_result_text2],
            )

            add_collection_button.click(
                add_collection,
                inputs=[collection_name_input, collection_desc_input, collection_type_input],
                outputs=[df_collection, maintenance_result_text2],
            )
            df_collection.select(
                fn=select_collection, inputs=df_collection,
                outputs=[selected_collection_name, selected_collection_desc, selected_collection_type])

            delete_collection_button.click(
                delete_collection,
                inputs=[selected_collection_name],
                outputs=[df_collection, maintenance_result_text2],
            )
            export_collection_button.click(
                export_collection,
                inputs=[selected_collection_name],
                outputs=maintenance_result_text2,
            )

        with gr.Tab("DB备份"):
            with gr.Row():
                backup_db_button = gr.Button("备份知识库")
            with gr.Row():
                maintenance_result_text3 = gr.Textbox(label="处理结果")

            backup_db_button.click(
                backup_db,
                inputs=[],
                outputs=maintenance_result_text3,
            )
