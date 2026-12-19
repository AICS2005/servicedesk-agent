import json
import time
from openai import OpenAI
from app.config import API_KEY, BASE_URL, MODEL_NAME
from app.tools import TOOLS, TOOL_RISK
from app.models import AgentDecision

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

SYSTEM_PROMPT = """
你是 IT 报修处理助手，只能调用以下工具：
1. query_asset(asset_id): 查询资产
2. check_warranty(asset_id): 判断是否在保
3. search_policy(query): 检索报修/保修/更换政策
4. create_ticket(asset_id, issue, priority): 创建工单，priority 为 low/medium/high
5. escalate_to_human(asset_id, reason): 转人工审批，用于设备更换、费用超限、过保争议

输出必须是 JSON，二选一：
{"action": "tool", "tool_name": "工具名", "tool_args": {...}}
{"action": "final", "answer": "给用户的回复"}

规则：
- 用户报修时先 query_asset，再 check_warranty，必要时 search_policy
- 在保设备：create_ticket，priority 默认 medium
- 过保设备：先 search_policy 查更换/付费政策，涉及更换或费用争议必须 escalate_to_human
- 用户明确提到更换、换新、费用争议，或过保后询问能否更换，必须调用 escalate_to_human
- 设备不存在：直接 final 说明，并建议转人工
- 不确定时 final 并说明需要补充信息
- 回答用户时引用政策来源，例如（来源：warranty.txt）
"""

def parse_json(text: str):
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except Exception:
        return None

def run_agent(user_message: str, max_steps: int = 6):
    start = time.time()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    tool_calls_log = []
    citations = []
    need_human = False
    intent = "unknown"
    total_tokens = 0
    json_retry = 0

    for step in range(max_steps):
        resp = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0,
        )
        total_tokens += resp.usage.total_tokens if resp.usage else 0
        content = resp.choices[0].message.content
        data = parse_json(content)

        if not data:
            json_retry += 1
            messages.append({"role": "assistant", "content": content})
            messages.append({"role": "user", "content": "请只输出合法 JSON，不要解释。"})
            continue

        try:
            decision = AgentDecision(**data)
        except Exception:
            messages.append({"role": "assistant", "content": content})
            messages.append({"role": "user", "content": "JSON 字段不符合要求，请按格式重新输出。"})
            continue

        if decision.action == "final":
            return {
                "intent": intent,
                "decision": "resolved",
                "reply": decision.answer or "",
                "need_human": need_human,
                "tool_calls": tool_calls_log,
                "citations": citations,
                "tokens": total_tokens,
                "elapsed_ms": int((time.time() - start) * 1000),
                "json_retry": json_retry,
            }

        tool_name = decision.tool_name
        tool_args = decision.tool_args or {}

        if tool_name not in TOOLS:
            messages.append({"role": "assistant", "content": content})
            messages.append({"role": "user", "content": f"工具 {tool_name} 不存在，请从白名单选择。"})
            continue

        try:
            result = TOOLS[tool_name](**tool_args)
        except TypeError as e:
            messages.append({"role": "assistant", "content": content})
            messages.append({"role": "user", "content": f"工具参数错误：{e}，请修正后重试。"})
            continue

        if isinstance(result, dict) and "error" in result:
            need_human = True

        if tool_name == "check_warranty":
            intent = "repair"
        if tool_name == "escalate_to_human":
            need_human = True
        if TOOL_RISK.get(tool_name) == "high":
            need_human = True
        if tool_name == "search_policy":
            for r in result.get("results", []):
                citations.append({"source": r["source"], "text": r["text"]})

        tool_calls_log.append({"tool": tool_name, "args": tool_args, "result": result})

        messages.append({"role": "assistant", "content": content})
        messages.append({
            "role": "user",
            "content": f"工具 {tool_name} 返回：{json.dumps(result, ensure_ascii=False)}。请继续。"
        })

    return {
        "intent": intent,
        "decision": "max_steps",
        "reply": "处理步骤超限，已转人工。",
        "need_human": True,
        "tool_calls": tool_calls_log,
        "citations": citations,
        "tokens": total_tokens,
        "elapsed_ms": int((time.time() - start) * 1000),
        "json_retry": json_retry,
    }