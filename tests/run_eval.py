import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.agent import run_agent

cases = json.load(open("tests/eval_cases.json", encoding="utf-8"))
tool_ok = 0
human_ok = 0
retry_total = 0
tokens_total = 0
ms_total = 0

for c in cases:
    r = run_agent(c["input"])
    tools = [t["tool"] for t in r["tool_calls"]]
    hit = all(t in tools for t in c["expect_tools"])
    human_match = r["need_human"] == c["expect_human"]
    tool_ok += hit
    human_ok += human_match
    retry_total += r.get("json_retry", 0)
    tokens_total += r["tokens"]
    ms_total += r["elapsed_ms"]
    print(f"{'PASS' if hit and human_match else 'FAIL'} | {c['input']} | tools={tools} | human={r['need_human']}")

n = len(cases)
print(f"\n工具命中率: {tool_ok}/{n} = {tool_ok/n:.0%}")
print(f"人工接管准确率: {human_ok}/{n} = {human_ok/n:.0%}")
print(f"JSON 重试次数: {retry_total}")
print(f"平均 token: {tokens_total//n}")
print(f"平均耗时: {ms_total//n} ms")