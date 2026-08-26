import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from api.models import ChatRequest, ChatResponse, StatusRequest, OfficeRequest, ChecklistRequest
from agents.graph import run_shorkari_sheba_workflow
from mcp_server.tools import generate_checklist, check_application_status, find_nearest_office

app = FastAPI(
    title="ShorkariSheba — Multi-Agent Government Service Navigator",
    description="Production-grade AI Multi-Agent system for Bangladeshi Government Service guidance (NID, Passport, Birth Registration, Land Record, Trade License).",
    version="1.0.0"
)

# Enable CORS for cross-origin web client requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ShorkariSheba AI Agent",
        "supported_services": ["NID", "Passport", "Birth Certificate", "Land Record", "Trade License"]
    }

@app.post("/api/chat", response_model=ChatResponse)
def handle_chat(req: ChatRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")

    output_state = run_shorkari_sheba_workflow(req.query.strip())
    
    return ChatResponse(
        query=output_state["query"],
        intent=output_state["intent"],
        confidence_score=output_state["confidence_score"],
        is_faithful=output_state["is_faithful"],
        is_escalated=output_state["is_escalated"],
        final_response=output_state["final_response"],
        citations=output_state.get("citations", []),
        tool_outputs=output_state.get("tool_outputs", []),
        trace_steps=output_state.get("trace_steps", [])
    )

@app.get("/api/tools/checklist")
def get_checklist_tool(service_type: str, applicant_details: str = ""):
    return generate_checklist(service_type, applicant_details)

@app.get("/api/tools/status")
def get_status_tool(tracking_id: str):
    return check_application_status(tracking_id)

@app.get("/api/tools/offices")
def get_office_tool(service_type: str, district: str):
    return find_nearest_office(service_type, district)

@app.post("/api/eval/run")
def run_evaluation_suite():
    from eval.evaluate import run_full_evaluation
    results = run_full_evaluation()
    return results

# Mount static frontend files
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/")
    def read_index():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
