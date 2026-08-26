from langgraph.graph import StateGraph, END
from agents.state import AgentState
from agents.router import query_understanding_agent
from agents.retriever_agent import rag_retriever_agent
from agents.mcp_agent import mcp_tool_use_agent
from agents.confidence_agent import hallucination_confidence_checker_agent
from agents.escalation_agent import escalation_router_agent
from agents.composer_agent import response_composer_agent

def route_confidence_edge(state: AgentState) -> str:
    """
    Conditional routing edge based on confidence score and faithfulness check.
    """
    if state.get("is_escalated", False):
        return "escalation_agent"
    return "composer_agent"

def build_shorkari_sheba_agent_graph():
    workflow = StateGraph(AgentState)

    # 1. Add Agent Nodes
    workflow.add_node("query_router", query_understanding_agent)
    workflow.add_node("rag_retriever", rag_retriever_agent)
    workflow.add_node("mcp_tools", mcp_tool_use_agent)
    workflow.add_node("confidence_checker", hallucination_confidence_checker_agent)
    workflow.add_node("escalation_agent", escalation_router_agent)
    workflow.add_node("composer_agent", response_composer_agent)

    # 2. Connect Linear Sequence Nodes
    workflow.set_entry_point("query_router")
    workflow.add_edge("query_router", "rag_retriever")
    workflow.add_edge("rag_retriever", "mcp_tools")
    workflow.add_edge("mcp_tools", "confidence_checker")

    # 3. Conditional Edge based on Confidence Score / Escalation Flag
    workflow.add_conditional_edges(
        "confidence_checker",
        route_confidence_edge,
        {
            "escalation_agent": "escalation_agent",
            "composer_agent": "composer_agent"
        }
    )

    # 4. Terminal Edges
    workflow.add_edge("escalation_agent", END)
    workflow.add_edge("composer_agent", END)

    return workflow.compile()

# Instantiated graph ready for API invocation
shorkari_sheba_agent_app = build_shorkari_sheba_agent_graph()

def run_shorkari_sheba_workflow(user_query: str) -> AgentState:
    initial_state: AgentState = {
        "query": user_query,
        "intent": "",
        "entities": {},
        "retrieved_chunks": [],
        "tool_outputs": [],
        "draft_response": "",
        "confidence_score": 0.0,
        "is_faithful": False,
        "is_escalated": False,
        "final_response": "",
        "citations": [],
        "trace_steps": []
    }
    
    final_output = shorkari_sheba_agent_app.invoke(initial_state)
    return final_output
