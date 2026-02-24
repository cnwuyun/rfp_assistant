# 页面函数
import gradio as gr

from common.llm_call import *

from work.setting import *

# 共通设定
from common.my_config import MyConfig

config = MyConfig()


def ui_setting():
    with gr.Blocks():
        with gr.Tab("向量搜索设定"):
            with gr.Row():
                doc_embedding_threshold = gr.Number(
                    label="文档向量检索阈值(0到1之间，默认0.9。越小越好。)",
                    value=config.embedding_threshold, precision=1)  # 取低于这个数的向量
            with gr.Row():
                doc_embedding_top_k = gr.Number(label="文档向量检索数量（默认设定25.）",
                                                value=config.embedding_top_k)
            with gr.Row():
                rerank_threshold = gr.Textbox(label="rerank阈值（0到1之间，默认0.4。越大越好。）",
                                              value=config.rerank_threshold)  # 取高于这个数的向量
            with gr.Row():
                rerank_top_k = gr.Textbox(label="rerank数量（默认设定5.）", value=config.rerank_top_k)

            with gr.Row():
                save_config_button = gr.Button("保存参数设定")
            with gr.Row():
                setting_result_text = gr.Textbox(label="处理结果")

            save_config_button.click(
                update_config,
                inputs=[doc_embedding_threshold, doc_embedding_top_k,
                        rerank_threshold, rerank_top_k],
                outputs=[setting_result_text],
            )
        # with gr.Tab("文件管理"):
        #     with gr.Blocks():
        #         with gr.Row():
        #             df_doc = gr.DataFrame(label="文件列表",
        #                                   headers=["ID", "文件名", "知识库", "创建日期"], value=load_doc())
        #
        #         with gr.Row():
        #             btn_update_doc = gr.Button("刷新")
        #             btn_delete_doc = gr.Button("删除")
        #
        #         with gr.Row():
        #             txt_selected_doc = gr.Textbox(label="选中的ID", visible=True)
        #             txt_selected_doc_name = gr.Textbox(label="选中的文件名", visible=True)
        #
        #             txt_list_result = gr.Textbox(label="处理结果")
        #
        #         df_doc.select(
        #             fn=select_doc, inputs=df_doc, outputs=[txt_selected_doc,txt_selected_doc_name])
        #         btn_update_doc.click(fn=load_doc, inputs=None, outputs=df_doc)
        #         btn_delete_doc.click(fn=delete_doc, inputs=[txt_selected_doc,txt_selected_doc_name], outputs=txt_list_result)

        with gr.Tab("大模型设定"):
            with gr.Tab("大模型列表"):
                with gr.Blocks():
                    with gr.Row():
                        df_llm = gr.DataFrame(label="大模型列表",
                                              headers=["ID", "模型名", "API_Key", "Base_url"], value=load_llm())

                    with gr.Row():
                        btn_update_llm = gr.Button("刷新")
                        btn_use_llm = gr.Button("使用该模型")
                        btn_delete_llm = gr.Button("删除该模型")

                    with gr.Row():
                        txt_selected_llm = gr.Textbox(label="选中的大模型ID", visible=True, value=get_selected_llm_id)
                        txt_list_result = gr.Textbox(label="处理结果")

                    btn_use_llm.click(fn=use_llm, inputs=txt_selected_llm, outputs=txt_list_result)
                    df_llm.select(
                        fn=select_llm, inputs=df_llm, outputs=txt_selected_llm)
                    btn_update_llm.click(fn=load_llm, inputs=None, outputs=df_llm)
                    btn_delete_llm.click(fn=delete_llm, inputs=txt_selected_llm, outputs=txt_list_result)

            with gr.Tab("大模型添加"):
                with gr.Blocks():
                    with gr.Row():
                        model_name = gr.Textbox(label="模型名称")
                        api_key = gr.Textbox(label="API Key")
                        base_url = gr.Textbox(label="Base URL")
                    with gr.Row():
                        txt_question = gr.Textbox(label="测试问题")
                        gr.Examples(examples=["你好，你是谁？", "今天是2023年10月6日，星期五，4天前是星期几，仅返回数字。"],
                                    inputs=txt_question)
                    with gr.Row():
                        btn_test = gr.Button("测试")
                        btn_save = gr.Button("保存")
                    with gr.Row():
                        txt_add_result = gr.Textbox(label="处理结果")

                    btn_save.click(fn=save_model, inputs=[model_name, api_key, base_url], outputs=txt_add_result)
                    btn_test.click(fn=test_model, inputs=[model_name, api_key, base_url, txt_question],
                                   outputs=txt_add_result)
