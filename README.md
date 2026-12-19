# ServiceDesk Agent

## 简介
基于 FastAPI + LLM 的 IT 报修处理 Agent，支持资产查询、保修判断、政策 RAG 检索、建单与高风险转人工。

## 架构
用户 → FastAPI → Agent 循环 → 工具白名单 → SQLite / BM25 检索
                    ↓
          JSON 校验 + 重试 + 最大步数 + 权限分级

## 差异化设计
- 工具白名单 + Pydantic 参数校验
- JSON 解析失败重试，超步数降级转人工
- 权限分级：escalate_to_human 强制 need_human；工具返回 error 时强制转人工
- 政策检索带引用来源
- 评测集与对比实验

## 运行
1. pip install -r requirements.txt
2. 配置 .env（DEEPSEEK_API_KEY）
3. python data/seed.py
4. uvicorn app.main:app --reload
5. 打开 http://127.0.0.1:8000/docs

## Docker 运行
```bash
docker build -t servicedesk-agent .
docker run -p 8000:8000 --env-file .env servicedesk-agent
```

## API
POST `/agent/chat`

```json
{"message": "D001 开不了机，帮我报修"}
```

## 评测结果
- 工具命中率：10/10 = 100%
- 人工接管准确率：10/10 = 100%
- JSON 重试次数：0
- 平均 token：1858
- 平均耗时：2402 ms

## 对比实验
- 纯 LLM 基线通过率：4/10 = 40%
- Agent + 工具方案通过率：9/10 = 90%

## 后续优化
- 检索层替换为 pgvector/Chroma
- 加 Langfuse 可观测
- 加前端页面