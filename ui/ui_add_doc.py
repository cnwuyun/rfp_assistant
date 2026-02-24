import gradio as gr
from work.doc_add import *

# 共通设定
from common.my_config import MyConfig

config = MyConfig()


def ui_add_doc():
    with gr.Blocks():
        with gr.Row():
            with gr.Column(scale=1):
                with gr.Row():
                    pdf_file_input = gr.File(label="上传PD,Excel,Markdown文件")
                with gr.Row():
                    filename_input = gr.Textbox(label="文件名", interactive=True)
                    btn_read_file = gr.Button("文件读取")
                    # get_file_list_button=gr.Button("获取文件列表")
                # get_file_list_button.click(
                #     get_file_list,
                #     inputs=[pdf_file_input],
                #     outputs=[filename_input],
                # )


                pdf_file_input.change(
                    get_file_name,
                    inputs=[pdf_file_input],
                    outputs=[filename_input],
                )

            with gr.Column(scale=1):
                with gr.Row():
                    chunk_size_input = gr.Number(label="文本块大小", value=200)
                    overlap_input = gr.Number(label="文本块重叠", value=20)

                with gr.Row():
                    btn_size_split = gr.Button("按大小分割")
                    btn_md_split = gr.Button("Markdown分割")
                    btn_flag_split = gr.Button("按照@@@进行分割")

                with gr.Row():
                    collection_input = gr.Dropdown(label="选择知识库", choices=load_collection_name_list(),
                                                   value="ALL")
                    btn_save_vector_db = gr.Button("存储到向量数据库")

                with gr.Row():
                    doc_work_result_text = gr.Textbox(label="处理结果", lines=1, interactive=True)

        with gr.Row():
            with gr.Column(scale=1):
                pdf_read_result_text = gr.Textbox(label="文件读取结果", interactive=True,lines=20)
            with gr.Column(scale=1):
                df_split_result = gr.DataFrame(label="分割结果", headers=["切片"], wrap=True, show_row_numbers=True,
                                               show_fullscreen_button=True, show_copy_button=True, max_height=1300,
                                               datatype="markdown")

        btn_read_file.click(
            read_file,
            inputs=[pdf_file_input],
            outputs=[pdf_read_result_text, doc_work_result_text],
        )
        btn_size_split.click(
            split_text_by_size,
            inputs=[pdf_read_result_text, chunk_size_input, overlap_input],
            outputs=[df_split_result, doc_work_result_text],
        )
        btn_md_split.click(
            split_markdown,
            inputs=[pdf_read_result_text],
            outputs=[df_split_result, doc_work_result_text],
        )
        btn_flag_split.click(
            split_text_by_flag,
            inputs=[pdf_read_result_text],
            outputs=[df_split_result, doc_work_result_text],
        )

        btn_save_vector_db.click(
            save_to_vector_db,
            inputs=[df_split_result, filename_input,collection_input],
            outputs=[doc_work_result_text],
        )
