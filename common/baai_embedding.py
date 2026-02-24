from chromadb import Documents, EmbeddingFunction, Embeddings
import requests
import numpy as np


class BAAIEmbeddingFunction(EmbeddingFunction):
    def __call__(self, input: Documents) -> Embeddings:
        # embed the documents somehow

        url = "https://api.siliconflow.cn/v1/embeddings"

        payload = {
            "model": "BAAI/bge-m3",
            "input": input,
            "encoding_format": "float"
        }
        print("payload: ", payload)
        headers = {
            "Authorization": "Bearer sk-mueakevbkdbdzumlgpcnwnxcikyywuynuipjygpsgyadsjeu",
            "Content-Type": "application/json"
        }

        response = requests.request("POST", url, json=payload, headers=headers)
        result = [np.array(data["embedding"], dtype=np.float32) for data in response.json()["data"]]

        # embeddings = response.json()["data"][0]["embedding"]
        return result
