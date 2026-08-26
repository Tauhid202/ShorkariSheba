import json
from agents.state import AgentState

def response_composer_agent(state: AgentState) -> AgentState:
    intent = state.get("intent", "General")
    retrieved = state.get("retrieved_chunks", [])
    tool_outputs = state.get("tool_outputs", [])
    citations = state.get("citations", [])
    query = state.get("query", "")

    response_parts = []

    # Title header
    response_parts.append(f"## 📋 Guide for {intent} Service in Bangladesh\n")
    response_parts.append(f"**Query:** *\"{query}\"*\n")

    # 1. Grounded Context Procedure Summary
    if retrieved:
        response_parts.append("### 📑 Key Procedural Information (Grounded Source)")
        for idx, chunk in enumerate(retrieved):
            sec_title = chunk.get("section_title", "Procedure")
            doc_title = chunk.get("doc_title", intent)
            text_body = chunk.get("text", "").strip()
            response_parts.append(f"#### {idx+1}. {sec_title} ({doc_title})\n{text_body}\n")

    # 2. Tool Execution Results (Checklist, Status, Office Locator)
    if tool_outputs:
        response_parts.append("### ⚡ Live MCP Tool Results")
        for tool in tool_outputs:
            t_name = tool.get("tool_name")
            t_out = tool.get("output", {})
            
            if t_name == "generate_checklist":
                response_parts.append(f"#### 📝 Required Documents & Fees Breakdown")
                docs = t_out.get("required_documents", [])
                if docs:
                    response_parts.append("**Required Documents:**")
                    for d in docs:
                        response_parts.append(f"- ✅ {d}")
                
                fees = t_out.get("fee_breakdown", {})
                if fees:
                    response_parts.append("\n**Official Fee Schedule:**")
                    for k, v in fees.items():
                        readable_k = k.replace('_', ' ').title()
                        response_parts.append(f"- 💵 **{readable_k}:** {v}")
                
                p_url = t_out.get("portal_url")
                if p_url:
                    response_parts.append(f"\n🌐 **Official Web Portal:** [{p_url}]({p_url})")

            elif t_name == "check_application_status":
                response_parts.append(f"#### 🔍 Application Tracking Status")
                if t_out.get("found"):
                    d = t_out.get("data", {})
                    response_parts.append(
                        f"- **Tracking ID:** `{d.get('tracking_id')}`\n"
                        f"- **Applicant Name:** {d.get('applicant_name')}\n"
                        f"- **Current Status:** `{d.get('status')}` ({d.get('current_stage')})\n"
                        f"- **Submission Date:** {d.get('submission_date')} | **Est. Completion:** {d.get('estimated_completion')}\n"
                        f"- **Official Remarks:** {d.get('remarks')}\n"
                    )
                else:
                    response_parts.append(f"⚠️ {t_out.get('message')}")
                    sample_ids = t_out.get("sample_valid_tracking_ids", [])
                    if sample_ids:
                        response_parts.append(f"**Sample valid tracking IDs to try:** `{', '.join(sample_ids)}`")

            elif t_name == "find_nearest_office":
                response_parts.append(f"#### 🏢 Nearest Regional Office Directory")
                off = t_out.get("office", {})
                dist = t_out.get("district")
                if off:
                    response_parts.append(
                        f"- **District:** {dist}\n"
                        f"- **Office Name:** {off.get('office_name')}\n"
                        f"- **Address:** {off.get('address')}\n"
                        f"- **Official Helpline:** 📞 `{off.get('helpline')}`\n"
                        f"- **Email Contact:** `{off.get('email')}`\n"
                        f"- **Operating Hours:** {off.get('working_hours')}\n"
                    )

    final_text = "\n\n".join(response_parts)
    state["final_response"] = final_text

    step_log = {
        "agent": "Response Composer Agent",
        "status": "COMPLETED",
        "output": f"Final grounded answer synthesized with {len(tool_outputs)} tool results."
    }
    state.setdefault("trace_steps", []).append(step_log)
    return state
