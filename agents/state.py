from typing import List, Dict, Any, Optional
from typing_extensions import TypedDict

class AgentState(TypedDict):
    query: str
    intent: str  # NID, Passport, Birth Certificate, Land Record, Trade License, Out-of-Scope
    entities: Dict[str, Any]
    retrieved_chunks: List[Dict[str, Any]]
    tool_outputs: List[Dict[str, Any]]
    draft_response: str
    confidence_score: float
    is_faithful: bool
    is_escalated: bool
    final_response: str
    citations: List[Dict[str, str]]
    trace_steps: List[Dict[str, str]]  # Active agent execution step logs
