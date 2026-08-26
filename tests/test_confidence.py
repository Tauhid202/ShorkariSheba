from agents.confidence_agent import hallucination_confidence_checker_agent

def test_high_confidence_flow():
    initial_state = {
        "intent": "Passport",
        "query": "Passport fee 10 years",
        "retrieved_chunks": [{"chunk_id": "p1", "text": "Passport fee for 10 years is BDT 5,750."}],
        "tool_outputs": [{"tool_name": "generate_checklist", "output": {}}],
        "trace_steps": []
    }
    res_state = hallucination_confidence_checker_agent(initial_state)
    assert res_state["confidence_score"] >= 0.65
    assert res_state["is_faithful"] is True
    assert res_state["is_escalated"] is False

def test_out_of_scope_escalation_flow():
    initial_state = {
        "intent": "Out-of-Scope",
        "query": "Canadian visa application",
        "retrieved_chunks": [],
        "tool_outputs": [],
        "trace_steps": []
    }
    res_state = hallucination_confidence_checker_agent(initial_state)
    assert res_state["confidence_score"] < 0.65
    assert res_state["is_faithful"] is False
    assert res_state["is_escalated"] is True
