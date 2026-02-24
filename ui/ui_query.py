# 页面函数
import gradio as gr
from sqlalchemy import label

from work.setting import get_all_models, get_selected_llm_id, use_llm
from work.rfp_query import *

# 共通设定
from common.my_config import MyConfig

config = MyConfig()


# 页内函数
def clear_query():
    return "", "", ""


def ui_query():
    with gr.Blocks():
        with gr.Row():
            model_input = gr.Dropdown(label="选择模型", choices=get_all_models(),
                                      value=get_selected_llm_id(),allow_custom_value=True)

            model_input.change(
                use_llm,
                inputs=[model_input],
                outputs=[]
            )
            knowledge_type_input = gr.Radio(label="知识库类型",
                                            choices=[config.knowledge_type_rfp, config.knowledge_type_pdf],
                                            value=config.knowledge_type_rfp)
            rfp_collection_input = gr.Dropdown(label="选择知识库", choices=load_collection_name_list(
                config.knowledge_type_rfp), value=get_selected_collection_name(config.knowledge_type_rfp),
                                               allow_custom_value=True)

            work_result_text = gr.Textbox(label="处理结果", lines=1)

            knowledge_type_input.change(
                change_collection_name_list,
                inputs=[knowledge_type_input],
                outputs=[rfp_collection_input],
            )
            # with gr.Column(scale=1):
        with gr.Row():
            with gr.Column(scale=1):
                with gr.Row():
                    rfp_file_input = gr.Dropdown(label="文件名查询",allow_custom_value=True,choices=["ALL"],value="ALL")
                with gr.Row():
                    with gr.Accordion("文件管理", open=False):
                        file_list_get_button = gr.Button("获取文件列表")
                        delete_file_data_button = gr.Button(value="删除文件数据")

            with gr.Column(scale=1):
                rfp_full_text_input = gr.Textbox(label="关键字查询问题(可选)", placeholder="请输入关键字",
                                                 lines=2)
            with gr.Column(scale=2):
                rfp_question_input = gr.Textbox(label="语义查询问题（语义查询必须）", placeholder="请输入问题",
                                                lines=3,
                                                value="")

        with gr.Row():
            with gr.Accordion("参数设定", open=False):
                with gr.Row():
                    doc_embedding_threshold = gr.Number(label="文档向量检索阈值", precision=1,
                                                        value=config.get_embedding_threshold())
                    doc_embedding_top_k = gr.Number(label="文档向量检索结果个数", precision=0,
                                                    value=config.get_embedding_top_k())
                    doc_rerank_threshold = gr.Number(label="rerank检索阈值", precision=1,
                                                     value=config.get_rerank_threshold())
                    doc_rerank_top_k = gr.Number(label="rerank检索结果个数", precision=0,
                                                 value=config.get_rerank_top_k())
        with gr.Row():
            doc_translate_to_english = gr.Button("问题翻译成英文")
            doc_semantic_search_button = gr.Button("语义查询")
            doc_rerank_button = gr.Button("重排序")
            doc_answer_by_rag_button = gr.Button("使用RAG生成答案")
            doc_normal_search_button = gr.Button("关键字查询")
            doc_load_all_knowledge_button = gr.Button("全部数据加载")

        with gr.Row():
            with gr.Column(scale=2):
                with gr.Row():
                    doc_df_output = gr.DataFrame(label="搜索结果", wrap=True, interactive=False,
                                                 column_widths=[10, 5, 30],
                                                 headers=["ID", "文件名", "分段内容"], line_breaks=True,
                                                 show_fullscreen_button=True, show_copy_button=True,
                                                 datatype="markdown", max_height=1000)

                with gr.Row():
                    doc_delete_this_row = gr.Button("删除这一行")
                    doc_generate_answer_from_list_button = gr.Button("使用上下文生成答案")
                    doc_generate_answer_by_llm_button = gr.Button("使用LLM生成答案")
                    doc_translate_to_zh = gr.Button("翻译成中文")

                with gr.Row():
                    doc_generate_result_text = gr.Markdown(label="使用上下文生成结果", line_breaks=True,
                                                           value="",show_label=True)
                with gr.Row():
                    doc_generate_result_by_llm_text = gr.Markdown(label="使用大模型生成结果", line_breaks=True,
                                                                  value="",show_label=True)
                with gr.Row():
                    doc_zh_text = gr.Markdown(label="中文翻译", line_breaks=True, value="中文翻译")

            with gr.Column(scale=1):
                doc_row_id = gr.Textbox(label="ID", lines=1, text_align="left", interactive=False)
                doc_row_filename = gr.Textbox(label="文件名", lines=1, text_align="left",show_copy_button=True)
                doc_row_content = gr.Textbox(label="内容", lines=15, text_align="left",show_copy_button=True)
                # doc_row_comment = gr.Textbox(label="备注", lines=1, text_align="left")
                doc_row_create_date = gr.Textbox(label="创建日期", lines=1, text_align="left")

                doc_translate_to_zh_button = gr.Button("内容翻译成中文")
                doc_translate_to_jp_button = gr.Button("内容翻译成日文")

                doc_update_button = gr.Button("更新知识库")
                doc_delete_button = gr.Button("从知识库删除")
                doc_update_delete_result_text = gr.Textbox(label="更新结果", lines=1)

            delete_file_data_button.click(
                detete_file_data,
                inputs=[rfp_collection_input, rfp_file_input],
                outputs=[work_result_text],
            )

            # RAG模型生成答案按钮点击事件
            doc_answer_by_rag_button.click(
                doc_answer_by_rag,
                inputs=[rfp_collection_input, rfp_question_input, rfp_file_input,
                        rfp_full_text_input, doc_embedding_threshold, doc_embedding_top_k,
                        doc_rerank_threshold, doc_rerank_top_k],
                outputs=[doc_df_output, doc_generate_result_text],
            )

            doc_translate_to_english.click(
                translate_content_to_english,
                inputs=[rfp_question_input],
                outputs=[rfp_question_input],
            )
            file_list_get_button.click(
                get_file_list,
                inputs=[doc_df_output],
                outputs=[rfp_file_input],
            )


            # 普通搜索按钮点击事件
            doc_normal_search_button.click(
                doc_normal_search_knowledge,
                inputs=[rfp_collection_input, rfp_file_input, rfp_full_text_input],
                outputs=[doc_df_output,work_result_text],
            )
            # 翻译按钮点击事件 - 将内容翻译成中文
            doc_translate_to_zh.click(
                translate_to_zh,
                inputs=[rfp_question_input, doc_generate_result_text],
                outputs=[doc_zh_text],
            )

            # 使用上下文生成答案按钮点击事件
            doc_generate_answer_from_list_button.click(
                generate_answer_from_list,
                inputs=[doc_df_output, rfp_question_input],
                outputs=[doc_generate_result_text],
            )
            # 使用大模型生成答案按钮点击事件
            doc_generate_answer_by_llm_button.click(
                doc_generate_answer_by_llm,
                inputs=[rfp_question_input],
                outputs=[doc_generate_result_by_llm_text],
            )
            # 加载所有知识库按钮点击事件
            doc_load_all_knowledge_button.click(
                doc_load_all_knowledge,
                inputs=[rfp_collection_input],
                outputs=[doc_df_output, work_result_text],
            )
            # 表格行选择事件
            doc_df_output.select(
                fn=doc_df_search_result_select,
                inputs=[doc_df_output, rfp_collection_input],
                outputs=[doc_row_id, doc_row_content, doc_row_filename, doc_row_create_date],
            )
            # 语义搜索按钮点击事件
            doc_semantic_search_button.click(
                doc_semantic_search_for_ui,
                inputs=[rfp_collection_input, rfp_question_input, rfp_file_input,
                        rfp_full_text_input, doc_embedding_threshold, doc_embedding_top_k],
                outputs=[doc_df_output, work_result_text],
            )
            # 删除当前行按钮点击事件
            doc_delete_this_row.click(
                doc_delete_search_result,
                inputs=[doc_row_id, doc_df_output],
                outputs=[doc_df_output, work_result_text],
            )
            # 重排序按钮点击事件
            doc_rerank_button.click(
                doc_rerank_knowledge_for_ui,
                inputs=[rfp_question_input, doc_df_output, doc_rerank_threshold, doc_rerank_top_k],
                outputs=[doc_df_output, work_result_text],
            )

            # 更新按钮点击事件
            doc_update_button.click(
                doc_update_knowledge,
                inputs=[rfp_collection_input, doc_row_id, doc_row_content],
                outputs=[doc_update_delete_result_text],
            )
            # 删除按钮点击事件
            doc_delete_button.click(
                doc_delete_knowledge,
                inputs=[rfp_collection_input, doc_row_id],
                outputs=[doc_update_delete_result_text],
            )
            doc_translate_to_zh_button.click(
                translate_content_to_zh,
                inputs=[doc_row_content],
                outputs=[doc_row_content],
            )
            doc_translate_to_jp_button.click(
                translate_content_to_jp,
                inputs=[doc_row_content],
                outputs=[doc_row_content],
            )