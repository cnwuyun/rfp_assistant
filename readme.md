conda create -n ai_learning python=3.11 -y
conda activate ai_learning
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

如果您想从源代码安装一个包，可以通过克隆主 LangChain 仓库，进入您想安装的包的目录，然后运行：
pip install -e .

pip install 包名 -i https://pypi.tuna.tsinghua.edu.cn/simple

python main_admin.py

### fastapi

fastapi dev fastapi1.py

fastapi run fastapi1.py


langchain_core
langchain
langchain_openai
langchain-deepseek
langchain_community
langchain-mcp-adapters
langchain_tavily
langsmith
langgraph
pandas
gradio
python-dotenv
chromadb
dashscope
openpyxl