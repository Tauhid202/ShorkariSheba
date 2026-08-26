from typing import List, Dict, Any
from agents.state import AgentState
from mcp_server.tools import generate_checklist, check_application_status, find_nearest_office

def mcp_tool_use_agent(state: AgentState) -> AgentState:
    query = state["query"].lower()
    intent = state.get("intent", "Out-of-Scope")
    entities = state.get("entities", {})
    tool_outputs: List[Dict[str, Any]] = []

    if intent == "Out-of-Scope":
        state["tool_outputs"] = []
        step_log = {
            "agent": "MCP Tool-Use Agent",
            "status": "SKIPPED",
            "output": "No MCP tools triggered for Out-of-Scope intent."
        }
        state.setdefault("trace_steps", []).append(step_log)
        return state

    tracking_id = entities.get("tracking_id")
    district = entities.get("district", "Dhaka")

    # 1. Trigger Status Lookup Tool if tracking ID is detected or query asks for tracking
    if tracking_id or any(k in query for k in ["status", "tracking", "track", "check application", "stage"]):
        t_id = tracking_id if tracking_id else "PASS-8829104"
        status_res = check_application_status(t_id)
        tool_outputs.append({
            "tool_name": "check_application_status",
            "input": {"tracking_id": t_id},
            "output": status_res
        })

    # 2. Trigger Office Locator Tool if query asks about office location/contact
    if any(k in query for k in ["office", "where", "location", "address", "helpline", "phone", "contact", "rpo"]):
        office_res = find_nearest_office(intent, district)
        tool_outputs.append({
            "tool_name": "find_nearest_office",
            "input": {"service_type": intent, "district": district},
            "output": office_res
        })

    # 3. Trigger Document Checklist Tool if query asks for documents/fees/procedures
    if any(k in query for k in ["checklist", "fee", "cost", "document", "requirement", "needed", "how to apply", "procedure", "steps"]):
        checklist_res = generate_checklist(intent, query)
        tool_outputs.append({
            "tool_name": "generate_checklist",
            "input": {"service_type": intent},
            "output": checklist_res
        })

    state["tool_outputs"] = tool_outputs
    
    tool_names = [t["tool_name"] for t in tool_outputs]
    step_log = {
        "agent": "MCP Tool-Use Agent",
        "status": "COMPLETED",
        "output": f"Executed MCP Tools via protocol: {tool_names if tool_names else 'None triggered'}"
    }
    state.setdefault("trace_steps", []).append(step_log)
    return state
