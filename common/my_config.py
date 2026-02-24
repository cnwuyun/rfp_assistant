import configparser
import configparser
import yaml
import os

# 加载环境变量
from dotenv import load_dotenv, find_dotenv
import logging

_ = load_dotenv(find_dotenv())


class MyConfig:
    def __init__(self):
        self.rdb_path = 'rdb/km'
        self.vdb_path = "./vdb"

        self.export_dir = "./export/"
        self.backup_dir = "./backup/"
        self.config_file = "config.yaml"
        self.temp_save_dir = "./doc/"

        self.embedding_threshold = None
        self.embedding_top_k = None
        self.rerank_threshold = None
        self.rerank_top_k = None

        self.knowledge_type_rfp="过去RFP"
        self.knowledge_type_pdf="英文PDF"


        # qwen embedding模型  换模型在这里
        self.embedding_api_base = os.environ["OPENAI_API_BASE"]
        self.embedding_api_key = os.environ["DASHSCOPE_API_KEY"]
        self.embedding_model_name = "text-embedding-v4"

        # BAAI  BAAI/bge-large-zh-v1.5 "BAAI/bge-m3"
        # self.embedding_api_base = "https://api.siliconflow.cn/v1/embeddings"
        # self.embedding_api_key = "sk-mueakevbkdbdzumlgpcnwnxcikyywuynuipjygpsgyadsjeu"
        # self.embedding_model_name = "BAAI/bge-large-zh-v1.5"
        self.load_config()


    def get_logging(self):
        # 配置日志格式和等级
        logging.basicConfig(
            filename="app.log",
            level=logging.INFO,  # 设置日志级别 DEBUG/INFO/WARNING/ERROR/CRITICAL
            format="%(asctime)s - %(levelname)s - %(message)s"
        )
        return logging

    def get_embedding_threshold(self):
        self.load_config()
        return self.embedding_threshold

    def get_embedding_top_k(self):
        self.load_config()
        return self.embedding_top_k

    def get_rerank_threshold(self):
        self.load_config()
        return self.rerank_threshold

    def get_rerank_top_k(self):
        self.load_config()
        return self.rerank_top_k

    def to_dict(self):
        return {
            'embedding_threshold': self.embedding_threshold,
            'embedding_top_k': self.embedding_top_k,
            'rerank_threshold': self.rerank_threshold,
            'rerank_top_k': self.rerank_top_k
        }

    def save_config(self):
        with open(self.config_file, 'w') as file:
            yaml.dump(self.to_dict(), file)

    def load_config(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as file:
                config_data = yaml.safe_load(file)
                if config_data:
                    self.embedding_threshold = float(
                        config_data.get('embedding_threshold', self.embedding_threshold))
                    self.embedding_top_k = int(config_data.get('embedding_top_k', self.embedding_top_k))
                    self.rerank_threshold = float(config_data.get('rerank_threshold', self.rerank_threshold))
                    self.rerank_top_k = int(config_data.get('rerank_top_k', self.rerank_top_k))
