from pydantic import BaseModel
from typing import Optional

class AgentDecision(BaseModel):
    action: str
    tool_name: Optional[str] = None
    tool_args: Optional[dict] = None
    answer: Optional[str] = None

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    intent: str
    decision: str
    reply: str
    need_human: bool
    tool_calls: list
    citations: list = []
    tokens: int = 0
    elapsed_ms: int = 0