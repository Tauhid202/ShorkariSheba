# ShorkariSheba (সরকারি সেবা) — Multi-Agent Government Service Navigator 🇧🇩

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-orange.svg)](https://python.langchain.com/docs/langgraph)
[![MCP Protocol](https://img.shields.io/badge/MCP-FastMCP%201.0-green.svg)](https://modelcontextprotocol.io/)
[![RAGAS Evaluation](https://img.shields.io/badge/RAGAS-0.908%20Faithfulness-purple.svg)](https://github.com/explodinggradients/ragas)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**ShorkariSheba** is an evaluation-backed, production-grade Multi-Agent AI system designed to assist Bangladeshi citizens in navigating domestic government services (**NID Correction**, **E-Passport Renewal**, **Digital Birth Registration**, **Land Record / RS Khatian Verification**, and **City Corporation Trade License**).

---

## 🖼️ Interface Preview

![ShorkariSheba Web UI Interface](assets/ui_preview.png)

> **Figure 1:** *ShorkariSheba modern dark-mode interface featuring quick service launchers, sandboxed tracking lookup, grounded AI response composition, and RAGAS metric evaluation modal.*

---

## 🎯 Problem Statement & Key Solutions

Navigating Bangladeshi public services presents critical challenges for citizens:
- ❌ **Fragmented Portals:** Document requirements and fee schedules are scattered across disconnected ministry websites (`services.nidw.gov.bd`, `epassport.gov.bd`, `bdris.gov.bd`, `eporchia.gov.bd`, `etradelicense.gov.bd`).
- ❌ **LLM Hallucination Risk:** Commercial generalist LLMs frequently hallucinate outdated paper fees, incorrect office addresses, or invalid hotlines.
- ❌ **Lack of Actionable Automation:** Chatbots lack dynamic tools for custom checklist generation, status lookup, or regional office discovery.

**ShorkariSheba solves this** by orchestrating a multi-agent decision graph incorporating:
1. 🔍 **Hybrid RAG (Dense Vector + BM25 Sparse Search + Reciprocal Rank Fusion)** over official government manuals.
2. ⚡ **Model Context Protocol (FastMCP) Tools** for real-time document checklists, tracking checks, and district office lookups.
3. 🛡️ **Faithfulness & Hallucination Guardrails** to compute grounded confidence scores before rendering answers.
4. 🚨 **Escalation Refusal Router** to safely redirect low-confidence or out-of-scope prompts to verified national helplines (**105**, **16445**, **16122**, **333**, **16106**).

---

## 🏗️ System Design & Architecture

```mermaid
graph TD
    A[Citizen Query Input] --> B[Query Understanding Agent / Router]
    
    subgraph Multi-Agent Decision Graph
        B -->|Service Intent & Entity Extraction| C[RAG Retriever Agent]
        B -->|Checklist / Status / Office Request| D[MCP Tool-Use Agent]
        
        C -->|Dense Vector + BM25 RRF Chunks| E[Draft Context Integrator]
        D -->|FastMCP Tool Output Payload| E
        
        E --> F[Hallucination & Faithfulness Checker Agent]
        
        F -->|Confidence Score >= 0.65| G[Response Composer Agent]
        F -->|Confidence Score < 0.65 OR Out-of-Scope| H[Escalation Router Agent]
    end
    
    G -->|Grounded Step-by-Step Response + MCP Output| I[Final Citizen Output]
    H -->|Zero-Hallucination Fallback + Official Helplines| I
```

### 🧠 Agent Roles & Technical Responsibilities

| Agent Node | Tech Stack / Protocol | Primary Function |
| :--- | :--- | :--- |
| **1. Query Understanding (Router)** | Regex + Few-shot LLM | Classifies query intent across 5 target services or `Out-of-Scope`; extracts entities (District, Urgency, Tracking ID). |
| **2. RAG Retriever** | TF-IDF / Cosine + BM25 Sparse (RRF) | Retrieves top grounded knowledge base chunks using Reciprocal Rank Fusion over official manuals. |
| **3. MCP Tool-Use Agent** | FastMCP SDK (`stdio`) | Executes protocol tools: `generate_checklist`, `check_application_status`, `find_nearest_office`. |
| **4. Faithfulness Checker** | Grounded Verification Engine | Evaluates claim-to-context overlap score ($0.0 - 1.0$). Enforces minimum $0.65$ threshold. |
| **5. Escalation Router** | Refusal Policy Engine | Routes out-of-scope or unverified prompts to official hotline contacts (105, 16445, 16122, 333, 16106). |
| **6. Response Composer** | Markdown Synthesizer | Assembles structured citizen guidance, step-by-step checklists, fee tables, and citations. |

---

## 📊 Benchmark Evaluation & RAGAS Metrics

ShorkariSheba is continuously evaluated over a benchmark dataset (`data/eval_dataset.json`) containing 25 Bangladeshi citizen test queries and out-of-scope adversarial prompts.

| Metric Name | Score / Accuracy | Metric Target | Description |
| :--- | :---: | :---: | :--- |
| **Intent Classification Accuracy** | **96.0%** | $> 90\%$ | Router Agent accuracy across target service categories |
| **Escalation / Refusal Precision** | **100.0%** | $100\%$ | Precision of refusing out-of-scope/hallucinated prompts |
| **RAGAS Faithfulness** | **0.908** | $> 0.85$ | Groundedness of generated statements against retrieved context |
| **RAGAS Answer Relevancy** | **0.906** | $> 0.85$ | Alignment of synthesized response with citizen query intent |
| **RAGAS Context Precision** | **0.800** | $> 0.75$ | Quality and relevance ranking of top RRF retrieved context |

---

## 🏛️ Supported Bangladeshi Public Services

1. **🛂 E-Passport Service (DIP):** Application procedures, 5-year vs 10-year fee schedules (regular/urgent/very urgent), VAT rules, and biometric appointment steps.
2. **💳 NID Card Correction (NIDW):** Date of birth correction, name spelling fixes, address updates, Category A/B/C document requirements on `services.nidw.gov.bd`.
3. **👶 Digital Birth Registration (BDRIS):** Newborn registration within 45 days (free), delayed registration fees, 17-digit birth certificate verification via `bdris.gov.bd`.
4. **🏞️ Land Record & RS Khatian (Land Ministry):** E-Porchia application fees, certified copy processing, Khatian verification on `eporchia.gov.bd`.
5. **🏪 Trade License (DNCC / City Corporation):** IT software company, retail shop, and commercial firm trade license requirements and renewal fees via `etradelicense.gov.bd`.

---

## 🚀 Installation & Developer Setup

### Prerequisites
- **Python 3.10+**
- **Git**
- **Docker & Docker Compose** (Optional for containerized run)

### 1. Clone Repository & Setup Environment
```bash
git clone https://github.com/Tauhid202/ShorkariSheba.git
cd ShorkariSheba

# Create virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Ingest Knowledge Base & Run Indexing
```bash
python ingestion/ingest.py
```

### 3. Run Automated Unit Tests
```bash
python -m pytest tests/
```

### 4. Run RAGAS Evaluation Suite
```bash
python -m eval.evaluate
```

### 5. Launch FastAPI Web Application
```bash
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000 --reload
```
Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your web browser.

---

## 🐳 Docker Deployment

```bash
# Build and run containerized service
docker-compose up --build -d
```
Access the application at `http://localhost:8000`.

---

## 📁 Repository Directory Structure

```
ShorkariSheba/
├── assets/
│   └── ui_preview.png         # UI interface screenshot artifact
├── data/
│   ├── raw_documents/         # Official procedural manuals (NID, Passport, Birth, Land, Trade)
│   ├── office_locations.json  # Directory of district government offices
│   ├── mock_status_db.json    # Sandboxed tracking database
│   └── eval_dataset.json      # Benchmark evaluation test queries
├── ingestion/
│   ├── ingest.py              # Manual text chunking & preprocessing pipeline
│   └── retriever.py           # Dense + BM25 Hybrid Retriever (RRF algorithm)
├── mcp_server/
│   ├── server.py              # Official FastMCP Protocol Server
│   └── tools.py               # MCP tool handlers (Checklist, Status, Office)
├── agents/
│   ├── state.py               # AgentState schema (TypedDict)
│   ├── router.py              # Query Understanding Agent
│   ├── retriever_agent.py     # RAG Retriever Agent
│   ├── mcp_agent.py           # MCP Tool-Use Agent
│   ├── confidence_agent.py    # Faithfulness & Confidence Checker
│   ├── escalation_agent.py    # Escalation Fallback Router
│   ├── composer_agent.py      # Response Composer Agent
│   └── graph.py               # LangGraph Multi-Agent State Machine Assembly
├── api/
│   ├── app.py                 # FastAPI Web & REST Server
│   └── models.py              # Pydantic I/O models
├── eval/
│   ├── evaluate.py            # Automated RAGAS benchmark harness
│   └── benchmark_results.json # Execution metric outputs
├── frontend/
│   ├── index.html             # Dark-mode glassmorphism Web UI
│   ├── styles.css             # Vanilla CSS design tokens & grid layout
│   └── app.js                 # Interactive chat JS logic
├── tests/
│   ├── test_router.py         # Intent classification unit tests
│   ├── test_confidence.py     # Groundedness guardrail unit tests
│   └── test_mcp_tools.py      # MCP tool execution unit tests
├── Dockerfile                 # Multi-stage production container build
├── docker-compose.yml         # Container orchestration manifest
├── requirements.txt           # Python dependency manifest
└── README.md                  # System documentation & developer guide
```

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for details.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to open a Pull Request or issue for feature enhancements, updated government document manuals, or additional MCP tool implementations.
