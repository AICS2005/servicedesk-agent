from contextlib import asynccontextmanager
from fastapi import FastAPI
import logging
import time
from app.db import init_db
from app.models import ChatRequest, ChatResponse
from app.agent import run_agent

logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="ServiceDesk Agent", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/agent/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    start = time.time()
    result = run_agent(req.message)
    elapsed = int((time.time() - start) * 1000)
    logging.info(
        f"msg={req.message} tools={len(result['tool_calls'])} "
        f"human={result['need_human']} tokens={result['tokens']} ms={elapsed}"
    )
    result["elapsed_ms"] = elapsed
    result.pop("json_retry", None)
    return result