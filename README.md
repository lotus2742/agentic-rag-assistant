# Agentic RAG 知识助手

面试级 AI Agent 项目：RAG 文档入库、LangGraph ReAct Agent、多工具调用、记忆系统、SSE 思考链可视化。

## 技术栈

- **Backend**: Python 3.11+ · FastAPI · LangGraph · Chroma
- **Frontend**: React · TypeScript · Vite（W7 起开发）

## 目录结构

```
agentic-rag-assistant/
├── backend/app/
│   ├── rag/          # W1–W2  RAG Pipeline
│   ├── agent/        # W3–W4  LangGraph Agent
│   ├── tools/        # W3,W5  工具注册
│   ├── memory/       # W8     记忆系统
│   └── api/routes/   # REST + SSE
└── frontend/         # W7+    React UI
```

## 学习与实践

按排期逐日实现，每日任务见上级目录 `week{N}/day{NN}/`。

- **W1 Day01**：FastAPI 脚手架 + `/health` + `.env` → 见 `week1/day01/02-编码任务-FastAPI脚手架.md`
- 技术方案：`wiki/Agentic-RAG知识助手-技术方案.md`

## 依赖（Day01 起安装）

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
