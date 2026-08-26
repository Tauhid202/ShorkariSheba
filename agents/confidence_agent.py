from agents.state import AgentState

def hallucination_confidence_checker_agent(state: AgentState) -> AgentState:
    intent = state.get("intent", "Out-of-Scope")
    retrieved = state.get("retrieved_chunks", [])
    tool_outputs = state.get("tool_outputs", [])
    query = state.get("query", "").lower()

    if intent == "Out-of-Scope":
        state["confidence_score"] = 0.15
        state["is_faithful"] = False
        state["is_escalated"] = True
        
        step_log = {
            "agent": "Hallucination / Confidence Checker Agent",
            "status": "COMPLETED",
            "output": "Query out-of-scope. Confidence Score: 0.15 < 0.65 threshold. Flagged for Escalation Router."
        }
        state.setdefault("trace_steps", []).append(step_log)
        return state

    # Evaluate groundedness based on retrieved context quality & tool matching
    groundedness = 0.0
    
    if len(retrieved) > 0:
        groundedness += 0.50

    if len(tool_outputs) > 0:
        groundedness += 0.35

    # Check for specific procedural terms in retrieved text
    combined_text = " ".join([c["text"].lower() for c in retrieved])
    if any(term in combined_text for term in ["gov.bd", "fee", "bdt", "document", "office", "helpline", "application"]):
        groundedness += 0.15

    confidence_score = min(round(groundedness, 2), 0.98)
    
    # Threshold for escalation: 0.65
    if confidence_score >= 0.65:
        state["is_faithful"] = True
        state["is_escalated"] = False
    else:
        state["is_faithful"] = False
        state["is_escalated"] = True

    state["confidence_score"] = confidence_score

    step_log = {
        "agent": "Hallucination / Confidence Checker Agent",
        "status": "COMPLETED",
        "output": f"Faithfulness Check Score: {confidence_score} | Is Grounded: {state['is_faithful']} | Escalation Triggered: {state['is_escalated']}"
    }
    state.setdefault("trace_steps", []).append(step_log)
    return state
