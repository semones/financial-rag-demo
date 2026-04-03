# 金融业务 RAG 智能客服

一个基于 LangChain + 通义千问 + Streamlit 的检索增强生成的智能客服

## 核心功能
- 📄 上传 `.txt` 文件，自动分块、向量化入库（MD5 去重）
- 💬 多轮对话，支持历史记忆
- 🔍 检索相关知识片段，结合大模型生成回答
- 🌊 流式输出
- 🗂️ 独立的知识库管理页面

## 技术栈
- 大模型：通义千问 `qwen3-max`
- 嵌入模型：`text-embedding-v4`
- 向量库：ChromaDB
- 框架：LangChain
- 前端：Streamlit

## 快速开始

### 1. 安装依赖
推荐使用 uv，一键创建虚拟环境，安装依赖
```bash
uv sync
```
### 2. 配置 API Key
需要申请阿里云百炼大模型的 API Key，获取后，在终端设置用户环境变量：

```bash
setx DASHSCOPE_API_KEY "Your API Key"
```

### 3. 启动服务
建议用 VS Code 打开项目，新建终端，自动进入**虚拟环境**。

1. 知识库构建：
```bash
streamlit run app_file_uploader.py
```
将`./data`目录下的`.txt`文件上传至知识库，自动在根目录生成`./chromadb`文件夹存储知识文档片段。
2. 深度检索：
```bash
streamlit run app_chat.py
```
可与智能客服进行交流，询问公司业务。

## 注意事项
本项目`./data`目录下的知识库数据完全基于 AI 生成，内容皆为虚构，仅供学习使用。
