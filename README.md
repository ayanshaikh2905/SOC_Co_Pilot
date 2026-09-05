# 🛡️ LLM-Assisted Autonomous SOC Co-Pilot

An academic, production-grade Security Operations Center (SOC) Co-Pilot platform powered by a multi-agent LLM system (LangGraph), real-time SIEM simulation across 7 log sources and 8 attack scenarios, SOAR automated playbooks, ML-driven incident grading (XGBoost), and SHAP explainability — all packaged in a stunning React dashboard.

---

## 🏛️ Architecture Overview

```
backend/
  api/              → FastAPI REST + WebSocket server
    routers/        → Endpoints: incidents, alerts, agents, explain, soar, threat_intel, simulator, summary, chat, auth, ws
  config/           → Settings (pydantic-settings: LLM provider, API keys, TI mock mode)
  data/             → Schema (Pydantic) + CSV loader + Synthetic generator
  siem/             → Modular SIEM Engine
    correlator/     → Groups raw alerts into incidents by entity & window
    detector/       → Applies detection rules & ML incident grade prediction
    simulator/      → 7 log sources + 8 attack scenarios live simulation engine
    threat_intel/   → VirusTotal + AbuseIPDB IP reputation client (configurable with mock fallback)
    ingestor.py     → Converts raw DataFrame rows into Alert objects
  ml/               → ML & Explainability Layer
    ml_engine.py    → XGBoost incident grading (TruePositive / BenignPositive / FalsePositive)
    shap_explainer.py → SHAP TreeExplainer feature attributions & plain-English reasoning
    models/         → Pre-trained soc_model.pkl + feature_names.pkl
  agents/           → Agentic AI System (LangGraph Multi-Agent Orchestration)
    orchestrator.py → Builds + runs LangGraph StateGraph directed DAG
    base.py         → Shared AgentState dataclass & AgentStatus enum
    incident_manager.py   → Agent 1: Ingest incident + initial ML prediction
    threat_intel_agent.py → Agent 2: IP threat intelligence enrichment
    threat_hunter.py      → Agent 3: Behavioral IOC detection
    mitre_mapper.py       → Agent 4: MITRE ATT&CK technique mapping
    risk_assessor.py      → Agent 5: Composite risk scoring & priority
    response_executor.py  → Agent 6: SOAR playbook selection & execution
    report_generator.py   → Agent 7: Executive report & timeline generation
    llm_client.py         → Unified Ollama / Google Gemini LLM client
  soar/             → Security Orchestration, Automation & Response (SOAR)
    executor.py     → Selects and executes the appropriate playbook
    playbooks/      → 8 dedicated playbooks (Bruteforce, Lateral Movement, Ransomware, Data Exfiltration, Privilege Escalation, Token Theft, Phishing Link, Cryptomining)
    actions/        → Simulated actions (block_ip, disable_user, isolate_device, revoke_token, quarantine_email, take_snapshot, etc.)
  websocket/        → WebSocket manager (broadcasts live alerts & agent progress)
  utils/            → Safe async execution helpers & logging utilities
  tests/            → Full automated pytest test suite across all modules

frontend/
  src/
    pages/          → Dashboard, IncidentDetail, LandingPage, ThreatsPage, LogsPage,
                      MitrePage, ArchitecturePage, SettingsPage
    components/     → Sidebar, AlertSidebar, AttackMap, EntityGraph, AgentStatusPanel,
                      ShapPanel, CopilotChat, IncidentTimeline, LiveAlertsChart, etc.
    hooks/          → useWebSocket (live streaming hook)
    context/        → AuthContext (Google OAuth + JWT)
```

---

## ✨ Features Summary

| Component | Details |
|---|---|
| **SIEM Engine** | Real-time alert ingestion, correlation, and rule-based + ML detection |
| **7 Log Sources** | Active Directory/Okta, Firewall, EDR, DNS, AWS CloudTrail, Email Gateway, Proxy |
| **8 Attack Types** | Brute Force, Lateral Movement, Ransomware, Token Theft, Data Exfiltration, Privilege Escalation, Phishing Link, Cryptomining |
| **ML Triage** | XGBoost model predicts TruePositive / BenignPositive / FalsePositive |
| **SHAP Explainability** | Top-10 feature contributions visualised per incident with plain-English reasoning |
| **Agentic AI Graph** | LangGraph orchestration: 7 specialized agents executing sequentially or parallelized |
| **8 SOAR Playbooks** | Dedicated playbooks executing simulated containment actions with step tracking |
| **Threat Intelligence** | Configurable VirusTotal & AbuseIPDB client with mock fallback when API keys absent |
| **Interactive Co-Pilot** | Incident-aware AI chat streaming context-rich security assistance |
| **WebSocket Streaming** | Real-time sub-second alert streaming and live agent state transitions |
| **Google OAuth** | Secure authentication with developer bypass mode for easy testing |

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.11+
- Node.js 18+ / npm 9+
- (Optional) [Ollama](https://ollama.ai) running locally for offline LLM features

### 2. Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

Copy `.env.example` to `.env`:

```powershell
copy .env.example .env
```

Configurable options in `.env`:
```env
LLM_PROVIDER=ollama            # "ollama" or "gemini"
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
GEMINI_API_KEY=                # Optional Gemini API key
TI_MOCK_MODE=true              # Set "false" + add keys for live Threat Intel APIs
ABUSEIPDB_API_KEY=             # Optional AbuseIPDB API key
VIRUSTOTAL_API_KEY=            # Optional VirusTotal API key
```

### 4. Run Backend Server

```powershell
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

- **API Documentation (Swagger UI):** http://127.0.0.1:8000/docs
- **Health Check:** http://127.0.0.1:8000/health

### 5. Run Frontend Dashboard

```powershell
cd frontend
npm install
npm run dev
```

- **React Dashboard:** http://localhost:5173

---

## ⚡ SOAR Playbooks (8 Attack Scenarios)

| Scenario | Primary Playbook Actions |
|---|---|
| `bruteforce` | Block Attacker IP → Disable Targeted Account → Force Password Reset → Notify Analyst → Create Ticket → Report → Mark Contained |
| `lateral_movement` | Isolate Device → Block IP → Disable Compromised Account → Revoke Session Tokens → Notify Analyst → Create Ticket → Report → Mark Contained |
| `ransomware` | Isolate Device → Capture Forensic Disk Snapshot → Block C2 IP → Disable User → Send Urgent Alert → Create High Priority Ticket → Report → Mark Contained |
| `data_exfiltration` | Block Exfiltration IP → Isolate Host → Take Disk Snapshot → Revoke User Tokens → Quarantine Email → Send Alert → Create Ticket → Report → Mark Contained |
| `privilege_escalation` | Disable Rogue Admin User → Isolate Host → Revoke OAuth Tokens → Block Attacker IP → Notify Analyst → Create Ticket → Report → Mark Contained |
| `token_theft` | Revoke Active Session/OAuth Tokens → Force Password & MFA Reset → Block Attacker IP → Disable User → Notify Analyst → Create Ticket → Report → Mark Contained |
| `phishing_link` | Quarantine Malicious Email → Block URL/IP → Reset User Password → Isolate User Device → Notify Analyst → Create Ticket → Report → Mark Contained |
| `cryptomining` | Isolate Host Device → Block Mining Pool IP → Take Forensic Disk Snapshot → Force Password Reset → Notify Analyst → Create Ticket → Report → Mark Contained |

---

## 📊 7 Log Sources & 8 Attack Scenarios

| Scenario | Log Sources Involved | MITRE ATT&CK Techniques |
|---|---|---|
| `bruteforce` | authentication | T1110 (Brute Force), T1078 (Valid Accounts) |
| `lateral_movement` | edr, firewall, authentication | T1003 (OS Credential Dumping), T1021 (Remote Services), T1078 |
| `ransomware` | email, edr | T1566 (Phishing), T1059 (Scripting), T1490 (Inhibit Recovery), T1486 (Data Encrypted) |
| `token_theft` | email, cloud_audit, authentication | T1566 (Phishing), T1528 (Steal Application Access Token), T1078, T1114 (Email Collection) |
| `data_exfiltration` | firewall, dns, proxy | T1071 (Application Layer Protocol), T1048 (Exfiltration Over Alternative Protocol), T1041 |
| `privilege_escalation` | authentication, edr, cloud_audit | T1078, T1548 (Abuse Elevation Control), T1136 (Create Account) |
| `phishing_link` | email, edr | T1566 (Phishing), T1059 (Command Interpreter) |
| `cryptomining` | edr, proxy | T1496 (Resource Hijacking) |

---

## 🧪 Comprehensive Test Suite

Run all automated unit and integration tests via pytest:

```powershell
.\backend\venv\Scripts\python.exe -m pytest backend/tests -v
```

Test coverage encompasses:
- `test_api.py` — REST API routes, auth store, health, stats
- `test_detector.py` — SIEM detection rules & ML grade tagging
- `test_correlator.py` — Alert correlation logic
- `test_ml_inference.py` — XGBoost model prediction
- `test_shap.py` — SHAP explainability calculations & reasoning
- `test_soar.py` — SOAR playbooks, action execution, executor history
- `test_agents.py` — LangGraph multi-agent pipeline orchestration
- `test_threat_intel.py` — VirusTotal & AbuseIPDB client (live mock)
- `test_simulator.py` — 7 log sources & 8 attack scenarios generation
- `test_websocket.py` — Real-time event broadcasting manager

---

## 📜 License

Academic & Open Source Project. Built for advanced SOC automation, AI-assisted security analysis, and academic research.
