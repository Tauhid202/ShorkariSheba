from agents.state import AgentState

def escalation_router_agent(state: AgentState) -> AgentState:
    intent = state.get("intent", "Out-of-Scope")
    query = state.get("query", "")
    confidence = state.get("confidence_score", 0.0)

    state["is_escalated"] = True

    fallback_text = (
        f"⚠️ **Escalation & Official Contact Notice**\n\n"
        f"Your query: *\"{query}\"*\n\n"
    )

    if intent == "Out-of-Scope":
        fallback_text += (
            f"**Reason:** This question appears to be out of scope for Bangladesh domestic government services (NID, Passport, Birth Registration, Land Record, Trade License).\n\n"
            f"To prevent hallucinated or unverified advice, ShorkariSheba has safely escalated your request.\n\n"
            f"### Official Helpline Directory for Further Assistance:\n"
            f"- 📞 **National Government Information Line:** Dial **333** (Available 24/7)\n"
            f"- 💳 **NID Service Hotline:** Dial **105** (`services.nidw.gov.bd`)\n"
            f"- 🛂 **E-Passport Call Center:** Dial **16445** (`epassport.gov.bd`)\n"
            f"- 🏞️ **Land Service Hotline:** Dial **16122** (`land.gov.bd` / `eporchia.gov.bd`)\n"
            f"- 🏪 **Local Government & Trade License:** Dial **333** or **16106** (`etradelicense.gov.bd`)\n"
        )
    else:
        fallback_text += (
            f"**Reason:** System confidence score ({confidence}) is below the required 0.65 threshold for verified procedural responses.\n\n"
            f"ShorkariSheba prioritizes grounded legal & procedural accuracy over unverified answers.\n\n"
            f"### Official Contacts & Portals for Grounded Help:\n"
            f"- **NID Desk:** Hotline **105** | Web: https://services.nidw.gov.bd\n"
            f"- **E-Passport Desk:** Hotline **16445** | Web: https://epassport.gov.bd\n"
            f"- **Birth Registration Desk:** Helpline **333** | Web: https://bdris.gov.bd\n"
            f"- **Land & Khatian Desk:** Hotline **16122** | Web: https://eporchia.gov.bd\n"
            f"- **City Corporation Trade License:** Hotline **16106** | Web: https://etradelicense.gov.bd\n"
        )

    state["final_response"] = fallback_text

    step_log = {
        "agent": "Escalation Router Agent",
        "status": "COMPLETED",
        "output": f"Escalated response generated safely. Intent: '{intent}' | Confidence: {confidence}"
    }
    state.setdefault("trace_steps", []).append(step_log)
    return state
