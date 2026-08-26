from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    query: str = Field(..., description="Citizen question or query regarding government service")

class ChatResponse(BaseModel):
    query: str
    intent: str
    confidence_score: float
    is_faithful: bool
    is_escalated: bool
    final_response: str
    citations: List[Dict[str, Any]]
    tool_outputs: List[Dict[str, Any]]
    trace_steps: List[Dict[str, Any]]

class StatusRequest(BaseModel):
    tracking_id: str

class OfficeRequest(BaseModel):
    service_type: str
    district: str

class ChecklistRequest(BaseModel):
    service_type: str
    applicant_details: Optional[str] = ""
