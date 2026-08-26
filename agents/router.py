import re
import os
from typing import Dict, Any, Tuple
from agents.state import AgentState

DISTRICTS = ["Dhaka", "Chittagong", "Sylhet", "Rajshahi", "Khulna", "Barisal", "Rangpur", "Mymensingh", "Cumilla", "Gazipur", "Narayanganj"]

OUT_OF_SCOPE_KEYWORDS = [
    "canada", "canadian", "crypto", "bitcoin", "marriage", "divorce", "university", "usa", "uk visa",
    "forex", "stock market", "casino", "football", "weather", "restaurant review", "hotel booking"
]

def classify_query_intent(query: str) -> Tuple[str, Dict[str, Any]]:
    q_lower = query.lower()
    entities = {
        "district": None,
        "tracking_id": None,
        "urgency": False,
        "document_mentioned": []
    }

    # Extract district if mentioned
    for d in DISTRICTS:
        if d.lower() in q_lower:
            entities["district"] = d
            break
            
    # Default to Dhaka if no district is specified
    if not entities["district"]:
        entities["district"] = "Dhaka"

    # Extract tracking ID pattern (e.g. PASS-8829104, NID-2026-88412, BIRTH-994012, LAND-551029, TRADE-774912)
    tracking_match = re.search(r'\b(NID|PASS|BIRTH|LAND|TRADE)-?\d{4,10}\b', query, re.IGNORECASE)
    if tracking_match:
        t_str = tracking_match.group(0).upper()
        entities["tracking_id"] = t_str
        if t_str.startswith("PASS"):
            return "Passport", entities
        elif t_str.startswith("NID"):
            return "NID", entities
        elif t_str.startswith("BIRTH"):
            return "Birth Certificate", entities
        elif t_str.startswith("LAND"):
            return "Land Record", entities
        elif t_str.startswith("TRADE"):
            return "Trade License", entities

    # Check urgency
    if any(u in q_lower for u in ["urgent", "express", "fast", "emergency", "super express"]):
        entities["urgency"] = True

    # Check Out-of-Scope first
    for oos in OUT_OF_SCOPE_KEYWORDS:
        if oos in q_lower and not any(gov in q_lower for gov in ["passport", "nid", "khatian", "birth", "trade"]):
            return "Out-of-Scope", entities

    # Service Intent Classification
    if any(k in q_lower for k in ["passport", "e-passport", "epassport", "rpo", "dip", "visiting country"]):
        intent = "Passport"
        entities["document_mentioned"].append("Passport")
    elif any(k in q_lower for k in ["nid", "national id", "voter id", "smart card", "father name", "mother name", "nidw"]):
        intent = "NID"
        entities["document_mentioned"].append("NID Card")
    elif any(k in q_lower for k in ["birth", "brc", "bdris", "newborn", "digital birth", "birth certificate"]):
        intent = "Birth Certificate"
        entities["document_mentioned"].append("Birth Certificate")
    elif any(k in q_lower for k in ["khatian", "land", "mutation", "namjari", "eporchia", "porchia", "dag", "mouza"]):
        intent = "Land Record"
        entities["document_mentioned"].append("Land Record / Khatian")
    elif any(k in q_lower for k in ["trade license", "trade", "business license", "etradelicense", "dncc", "dscc", "city corporation"]):
        intent = "Trade License"
        entities["document_mentioned"].append("Trade License")
    else:
        # Fallback keyword check or default to out-of-scope if completely unrelated
        if any(w in q_lower for w in ["fee", "document", "office", "helpline", "status", "apply", "renewal", "correction"]):
            intent = "NID" # Default procedure query
        else:
            intent = "Out-of-Scope"

    return intent, entities

def query_understanding_agent(state: AgentState) -> AgentState:
    query = state["query"]
    intent, entities = classify_query_intent(query)
    
    state["intent"] = intent
    state["entities"] = entities
    
    step_log = {
        "agent": "Query Understanding Agent (Router)",
        "status": "COMPLETED",
        "output": f"Classified Intent: '{intent}' | Extracted Entities: {entities}"
    }
    state.setdefault("trace_steps", []).append(step_log)
    return state
