from agents.state import AgentState
from ingestion.retriever import get_retriever

def rag_retriever_agent(state: AgentState) -> AgentState:
    query = state["query"]
    intent = state.get("intent", "Out-of-Scope")

    if intent == "Out-of-Scope":
        state["retrieved_chunks"] = []
        step_log = {
            "agent": "RAG Retriever Agent",
            "status": "SKIPPED",
            "output": "Query is Out-of-Scope; skipping hybrid vector search."
        }
        state.setdefault("trace_steps", []).append(step_log)
        return state

    retriever = get_retriever()
    retrieved = retriever.hybrid_search(query=query, service_filter=intent, top_k=4)

    state["retrieved_chunks"] = retrieved
    
    citations = []
    for c in retrieved:
        citations.append({
            "source_file": c["source_file"],
            "section_title": c["section_title"],
            "doc_title": c["doc_title"],
            "chunk_id": c["chunk_id"]
        })
    state["citations"] = citations

    step_log = {
        "agent": "RAG Retriever Agent",
        "status": "COMPLETED",
        "output": f"Retrieved {len(retrieved)} grounded context chunks via Dense+BM25 Hybrid RRF."
    }
    state.setdefault("trace_steps", []).append(step_log)
    return state
