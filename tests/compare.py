import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from openai import OpenAI
from app.config import API_KEY, BASE_URL, MODEL_NAME
from app.agent import run_agent

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
cases = json.load(open("tests/eval_cases.json", encoding="utf-8"))

def baseline_answer(msg):
    resp = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "你是 IT 报修助手，直接回答用户。"},
            {"role": "user", "content": msg},
        ],
        temperature=0,
    )
    return resp.choices[0].message.content

base_ok = 0
agent_ok = 0

for c in cases:
    b = baseline_answer(c["input"])
    b_hit = any(k in b for k in ["保修", "工单", "过保", "政策"]) and (not c["expect_human"] or "人工" in b)
    base_ok += b_hit

    r = run_agent(c["input"])
    tools = [t["tool"] for t in r["tool_calls"]]
    a_hit = all(t in tools for t in c["expect_tools"]) and r["need_human"] == c["expect_human"]
    agent_ok += a_hit

n = len(cases)
print(f"纯 LLM 基线通过: {base_ok}/{n} = {base_ok/n:.0%}")
print(f"Agent+工具 通过: {agent_ok}/{n} = {agent_ok/n:.0%}")