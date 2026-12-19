import datetime
from app.db import query_asset as db_query_asset, insert_ticket
from app.policy_rag import search_policy as rag_search

def tool_query_asset(asset_id: str) -> dict:
    """查询资产信息。"""
    asset = db_query_asset(asset_id)
    if not asset:
        return {"error": f"资产 {asset_id} 不存在"}
    return asset

def tool_check_warranty(asset_id: str) -> dict:
    """判断资产是否在保。"""
    asset = db_query_asset(asset_id)
    if not asset:
        return {"error": f"资产 {asset_id} 不存在"}
    until = datetime.date.fromisoformat(asset["warranty_until"])
    today = datetime.date.today()
    in_warranty = today <= until
    return {
        "asset_id": asset_id,
        "warranty_until": asset["warranty_until"],
        "in_warranty": in_warranty,
        "reason": "在保修期内" if in_warranty else "已过保修期",
    }

def tool_search_policy(query: str) -> dict:
    """检索报修/保修/更换政策。"""
    results = rag_search(query)
    if not results:
        return {"results": [], "message": "未检索到相关政策"}
    return {"results": results}

def tool_create_ticket(asset_id: str, issue: str, priority: str = "medium") -> dict:
    """创建维修工单。priority 只能是 low/medium/high。"""
    if priority not in ("low", "medium", "high"):
        return {"error": "priority 必须是 low/medium/high"}
    ticket_id = insert_ticket(asset_id, issue, priority)
    return {"ticket_id": ticket_id, "status": "created", "priority": priority}

def tool_escalate_to_human(asset_id: str, reason: str) -> dict:
    """高风险操作转人工审批。"""
    return {
        "status": "escalated",
        "asset_id": asset_id,
        "reason": reason,
        "message": "已转人工审批，请等待 IT 主管处理",
    }

TOOLS = {
    "query_asset": tool_query_asset,
    "check_warranty": tool_check_warranty,
    "search_policy": tool_search_policy,
    "create_ticket": tool_create_ticket,
    "escalate_to_human": tool_escalate_to_human,
}

TOOL_RISK = {
    "query_asset": "low",
    "check_warranty": "low",
    "search_policy": "low",
    "create_ticket": "medium",
    "escalate_to_human": "high",
}