# 🛡️ Comprehensive Technical Documentation & Architecture Guide
## LLM-Assisted Autonomous SOC Co-Pilot (PBL_SOC_Copilot)

---

## 📋 Executive Overview

**LLM-Assisted Autonomous SOC Co-Pilot** is an academic and production-grade **Security Operations Center (SOC)** automation and intelligence platform. It bridges traditional SIEM detection with modern **Agentic AI (LangGraph multi-agent systems)**, **Machine Learning triage (XGBoost + SHAP explainability)**, **SOAR playbook execution**, and **real-time WebSocket streaming** in a modern React dashboard.

### Core Objectives
1. **Reduce Analyst Fatigue**: Automatically correlate raw log alerts into unified incidents and grade them using ML models to filter false positives.
2. **Explainable AI (XAI)**: Provide exact, quantitative SHAP feature attributions and human-readable natural language reasoning for every prediction.
3. **Autonomous Multi-Agent Investigation**: Deploy specialized AI agents built on LangGraph that enrich threat intel, hunt for behavioral IOCs, map tactics to MITRE ATT&CK, assess composite risk, and generate executive reports.
4. **Automated Response (SOAR)**: Trigger containment playbooks (IP blocking, user disabling, device isolation, token revocation) based on attack scenarios.
5. **Real-time Incident Operations**: Stream live log alerts, agent execution progress, and playbook updates over WebSockets directly to an interactive dashboard.

---

## 🏛️ End-to-End System Architecture

```mermaid
graph TD
    subgraph "1. Data & Log Ingestion Layer"
        Sim["Log Simulator (7 Sources)"] --> AlertStream["Alert Stream"]
        Sources["Log Sources:<br/>• Auth (AD/Okta)<br/>• Firewall<br/>• EDR<br/>• DNS<br/>• Cloud Audit<br/>• Email Gateway<br/>• Proxy"] --> Sim
    end

    subgraph "2. SIEM Engine"
        AlertStream --> Correlator["SIEM Correlator<br/>(Group by IncidentId & Entities)"]
        Correlator --> Detector["SIEM Detector<br/>(Apply 6 Rules + ML Grade)"]
    end

    subgraph "3. Machine Learning & XAI Layer"
        Detector --> XGBoost["XGBoost Classifier<br/>(TruePositive / Benign / FalsePositive)"]
        XGBoost --> SHAP["SHAP Explainer<br/>(TreeExplainer + Natural Language Reasoning)"]
    end

    subgraph "4. Agentic AI Pipeline (LangGraph DAG)"
        SHAP --> AG1["Incident Manager Agent"]
        AG1 --> AG2["Threat Intel Agent"]
        AG2 --> AG3["Threat Hunter Agent"]
        AG3 --> AG4["MITRE Mapper Agent"]
        AG4 --> AG5["Risk Assessor Agent"]
        AG5 --> AG6["Response Executor Agent"]
        AG6 --> AG7["Report Generator Agent"]
    end

    subgraph "5. SOAR Automated Response Engine"
        AG6 --> SOAR["SOAR Playbook Executor"]
        SOAR --> Playbooks["8 Playbooks:<br/>Bruteforce, Ransomware, Lateral Movement,<br/>Token Theft, Data Exfil, PrivEsc, Phishing, Mining"]
        Playbooks --> Actions["Actions:<br/>block_ip, disable_user, isolate_device,<br/>revoke_token, quarantine_email, snapshot"]
    end

    subgraph "6. API & Streaming Server (FastAPI)"
        FastAPI["FastAPI App & Routers"]
        WS["WebSocket Broadcaster"]
        FastAPI --- WS
        AG1 -. Progress updates .-> WS
        AG2 -. Progress updates .-> WS
        AG3 -. Progress updates .-> WS
        AG4 -. Progress updates .-> WS
        AG5 -. Progress updates .-> WS
        AG6 -. Progress updates .-> WS
        AG7 -. Progress updates .-> WS
        Sim -. Live alerts .-> WS
    end

    subgraph "7. Frontend Dashboard (React + Vite)"
        WS ==> React["React Dashboard"]
        React --> Pages["Pages:<br/>Dashboard, Incident Detail, Threat Hunting,<br/>MITRE Matrix, Logs, Architecture, Settings"]
    end
```

---

## 🔍 Detailed Component Deep-Dive

### 1. Data Schema & Models (backend/data/schema.py)

The data contracts define the core domain entities used across the SIEM engine, ML pipeline, agents, and API:

- **`Alert`**: Represents an individual security event originating from a log source.
  - Fields: `IncidentId`, `AlertTitle`, `Category`, `MitreTechniques`, `SuspicionLevel` (0.0 to 1.0), `IpAddress`, `DeviceName`, `AccountUpn`, `CountryCode`, `IncidentGrade`, `LogSource`.
- **`Incident`**: Aggregated group of alerts sharing an `IncidentId`.
  - Fields: `IncidentId`, `alerts`, `unique_ips`, `unique_devices`, `unique_accounts`, `unique_countries`, `categories`, `mitre_techniques`, `max_suspicion`, `alert_count`, `IncidentGrade`.
- **`DetectionFlag`**: Rule trigger result with severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) and description.
- **`FlaggedIncident`**: An `Incident` bundled with its triggered `DetectionFlags`.

---

### 2. SIEM Engine (backend/siem)

#### A. Log Simulator (siem/simulator/simulator.py)
- **7 Log Sources**:
  1. `authentication` — Active Directory / Okta sign-in logs.
  2. `firewall` — Network traffic & firewall logs.
  3. `edr` — Endpoint Detection & Response agent logs.
  4. `dns` — DNS query logs.
  5. `cloud_audit` — AWS CloudTrail / cloud management logs.
  6. `email` — Secure Email Gateway logs.
  7. `proxy` — Secure Web Gateway / web proxy logs.

- **8 Attack Scenarios**:
  1. `bruteforce`: Multi-stage login brute forcing & password spraying.
  2. `lateral_movement`: Credential dumping (LSASS) -> SMB lateral movement -> RDP login.
  3. `ransomware`: Phishing link -> PowerShell execution -> Shadow copy deletion (T1490) -> Encryption (T1486).
  4. `token_theft`: Phishing link -> OAuth token theft (T1528) -> Inbox rule creation (T1114).
  5. `data_exfiltration`: C2 beaconing -> DNS tunneling (T1048) -> Outbound HTTP exfiltration.
  6. `privilege_escalation`: Initial sign-in -> UAC bypass (T1548) -> Rogue admin creation (T1136).
  7. `phishing_link`: Inbound email -> Link click -> Browser process spawning command interpreter.
  8. `cryptomining`: Mining executable -> High CPU consumption -> Pool IP connection.

#### B. Alert Correlator (siem/correlator/correlator.py)
- Groups raw alerts by `IncidentId`.
- Deduplicates entity identifiers (`unique_ips`, `unique_devices`, `unique_accounts`, `unique_countries`).
- Aggregates all observed MITRE ATT&CK techniques and alert categories.
- Calculates `max_suspicion` across all aggregated alerts.

#### C. Detection Rules (siem/detector/detector.py)
Applies 6 specialized detection rules to each correlated incident:
1. `HIGH_SUSPICION` (CRITICAL): Fires if `max_suspicion >= 0.7`.
2. `MULTI_IP` (HIGH): Fires if unique IP count `>= 3`.
3. `CROSS_DEVICE_ACCOUNT` (HIGH): Same user account detected across 2+ distinct devices (Pass-the-Hash / Session Reuse indicator).
4. `GEO_ANOMALY` (MEDIUM): Incident spans 2+ distinct countries (Impossible Travel indicator).
5. `HIGH_RISK_MITRE` (HIGH): Matches curated high-risk MITRE techniques (`T1078`, `T1110`, `T1059`, `T1566`, `T1071`, `T1003`, `T1486`, `T1190`, `T1528`, `T1490`).
6. `ML_GRADE_PREDICTION` (ML-driven): Attaches XGBoost classification prediction.

---

### 3. Machine Learning & SHAP Explainability (backend/ml)

#### A. XGBoost Classifier (ml/ml_engine.py)
- Trained on enterprise SOC data patterns inspired by Microsoft GUIDE dataset.
- Classifies incidents into 3 grades:
  - `TruePositive`: Real malicious threat requiring immediate containment.
  - `BenignPositive`: True security event, but benign/authorized context.
  - `FalsePositive`: Benign trigger / false alarm.
- Performance optimization: Uses zero-copy NumPy matrix feature vector mapping instead of DataFrame construction for sub-millisecond inference.

#### B. SHAP Explainer (ml/shap_explainer.py)
- Integrates `shap.TreeExplainer` for exact game-theoretic feature contribution calculation.
- Returns top 10 features driving the classification.
- Categorizes feature impact into `increases_risk` (positive SHAP score) vs `decreases_risk` (negative SHAP score).
- Formulates plain-English reasoning (e.g., *"The model classifies this incident as TruePositive with 94.2% confidence. Key factors: MITRE T1486, EDR Category, Suspicion Score 0.95."*).
- Implements an analytical heuristic fallback if serialized model weights are unavailable.

---

### 4. Agentic AI Architecture (LangGraph DAG) (backend/agents)

The SOC Co-Pilot utilizes a multi-agent orchestration framework powered by **LangGraph** (with a seamless fallback sequential execution runner).

```
IncidentManager ➔ ThreatIntel ➔ ThreatHunter ➔ MitreMapper ➔ RiskAssessor ➔ ResponseExecutor ➔ ReportGenerator
```

#### Shared State (agents/base.py)
All agents share a unified `AgentState` dataclass containing input details, agent results, priority, risk metrics, SOAR outcomes, and real-time execution status tracking.

#### The 7 Specialized Agents
1. **IncidentManager Agent** (agents/incident_manager.py):
   - Ingests the incident and runs initial XGBoost + SHAP inference.
2. **ThreatIntel Agent** (agents/threat_intel_agent.py):
   - Extracts all external IPs from the incident and queries VirusTotal and AbuseIPDB.
   - Summarizes reputation scores, malicious flags, ISP, and country details.
3. **ThreatHunter Agent** (agents/threat_hunter.py):
   - Analyzes behavioral patterns across log sources for lateral movement, privilege escalation, command execution, and data exfiltration.
4. **MitreMapper Agent** (agents/mitre_mapper.py):
   - Maps observed alert details to MITRE ATT&CK techniques, tactics, sub-techniques, and execution vectors.
5. **RiskAssessor Agent** (agents/risk_assessor.py):
   - Calculates a composite risk score (0–100) combining ML confidence, suspicion scores, threat intel indicators, and MITRE severity.
   - Assigns priority: `Priority 1 (Critical)`, `Priority 2 (High)`, `Priority 3 (Medium)`, `Priority 4 (Low)`.
6. **ResponseExecutor Agent** (agents/response_executor.py):
   - Evaluates incident attack scenario and triggers the matching SOAR playbook.
7. **ReportGenerator Agent** (agents/report_generator.py):
   - Compiles findings into an executive markdown summary, chronological attack timeline, and analyst recommendation list.

#### Unified LLM Client (agents/llm_client.py)
- Supports local offline models via **Ollama** (`llama3.1`) and cloud APIs via **Google Gemini**.
- Fallback hierarchy: Configured Provider -> Alternative Provider -> Dynamic Rule-Based Template Generator (ensuring system resilience even offline).

---

### 5. SOAR Engine & Automated Response (backend/soar)

#### Execution Flow & Playbooks
The `SOARExecutor` maps incident scenarios to 8 automated playbooks:

| Scenario | Playbook Name | Key Automated Actions |
|---|---|---|
| `bruteforce` | Brute Force Playbook | Block Attacker IP ➔ Disable Account ➔ Force Password Reset ➔ Create Ticket ➔ Mark Contained |
| `lateral_movement` | Lateral Movement Playbook | Isolate Device ➔ Block IP ➔ Disable Compromised User ➔ Revoke Session Tokens ➔ Mark Contained |
| `ransomware` | Ransomware Response Playbook | Isolate Device ➔ Capture Forensic Snapshot ➔ Block C2 IP ➔ Disable User ➔ Urgent Alert ➔ Mark Contained |
| `token_theft` | Token Theft Playbook | Revoke Session/OAuth Tokens ➔ Reset Password & MFA ➔ Block Attacker IP ➔ Disable Account ➔ Mark Contained |
| `data_exfiltration` | Exfiltration Playbook | Block Exfiltration IP ➔ Isolate Host ➔ Take Disk Snapshot ➔ Revoke User Tokens ➔ Mark Contained |
| `privilege_escalation` | PrivEsc Response Playbook | Disable Rogue Admin ➔ Isolate Host ➔ Revoke OAuth Tokens ➔ Block IP ➔ Mark Contained |
| `phishing_link` | Phishing Link Playbook | Quarantine Email ➔ Block URL/IP ➔ Reset Password ➔ Isolate Device ➔ Mark Contained |
| `cryptomining` | Cryptomining Playbook | Isolate Device ➔ Block Mining Pool IP ➔ Capture Snapshot ➔ Reset Password ➔ Mark Contained |

---

### 6. Threat Intelligence Integration (backend/siem/threat_intel)

- **Live APIs**:
  - **VirusTotal API v3**: Fetches malicious engine detection counts and analysis statistics.
  - **AbuseIPDB API v2**: Fetches abuse confidence score, ISP, usage type, and report history.
- **Deterministic Mock Fallback**:
  - When `TI_MOCK_MODE=true` or API keys are missing, uses deterministic seed hashing (`sum(ord(c) for c in ip)`) so that identical IPs yield consistent mock threat intelligence data.

---

### 7. FastAPI Backend & Streaming (backend/api)

#### Routers Summary
- `/api/auth`: Google OAuth authentication & developer bypass mode.
- `/api/incidents`: Query correlated incidents, filter by severity/grade, retrieve single incident details.
- `/api/alerts`: Ingest raw alerts, query alert lists.
- `/api/agents`: Trigger agentic pipeline execution, fetch agent execution history & statuses.
- `/api/explain`: Retrieve SHAP feature contributions and reasoning for an incident.
- `/api/soar`: List available playbooks, trigger manual playbook execution, view history.
- `/api/threat-intel`: Query IP reputation manually.
- `/api/simulator`: Start/stop simulation, trigger manual attack scenarios (`bruteforce`, `ransomware`, etc.).
- `/api/chat`: Context-aware Co-Pilot chat assistant streaming security answers.
- `/ws`: WebSocket endpoint broadcasting real-time alerts, agent step updates, and playbook status changes.

---

### 8. React Frontend Dashboard (frontend/src)

Built with Vite, React, and Vanilla CSS with modern styling (glassmorphism, vibrant dark colors, smooth transitions).

#### Primary Views (frontend/src/pages)
1. **`LandingPage.jsx`**: Hero section, key metrics, features grid, and quick start access.
2. **`Dashboard.jsx`**: High-level SOC metrics, live alert velocity chart, incident distribution pie chart, geographic attack map, category breakdown, simulation controls.
3. **`IncidentDetail.jsx`**: Comprehensive 360° incident management hub:
   - **Agent Status Panel**: Real-time progress indicators for all 7 LangGraph agents.
   - **SHAP Panel**: Visual bar chart of top 10 feature contributions and plain-English AI reasoning.
   - **SOAR Execution View**: Step-by-step containment playbook tracker.
   - **Copilot Chat**: AI Assistant with direct incident context.
   - **Incident Timeline**: Interactive attack sequence timeline.
   - **Entity Graph**: Network graph linking IPs, Devices, and User Accounts.
4. **`LogsPage.jsx`**: Real-time log table with filtering across 7 log sources.
5. **`ThreatsPage.jsx`**: IP reputation search tool & threat intelligence lookup.
6. **`MitrePage.jsx`**: Interactive MITRE ATT&CK matrix view mapping observed techniques.
7. **`ArchitecturePage.jsx`**: Dynamic architectural map explaining component connections.
8. **`NotificationsPage.jsx` & `SettingsPage.jsx`**.

---

## 🧪 Comprehensive Testing Suite

The repository includes complete test coverage using `pytest` located in `backend/tests`:

```powershell
# Run the complete test suite
.\backend\venv\Scripts\python.exe -m pytest backend/tests -v
```

### Test Modules
- `test_api.py` — Verifies FastAPI endpoints, auth stores, and health checks.
- `test_detector.py` — Validates all 6 SIEM detection rules.
- `test_correlator.py` — Verifies alert aggregation by `IncidentId`.
- `test_ml_inference.py` — Tests XGBoost model loading and probability scoring.
- `test_shap.py` — Verifies SHAP tree explainer and heuristic fallback generation.
- `test_soar.py` — Validates 8 playbook execution flows and action handlers.
- `test_agents.py` — Tests LangGraph DAG execution and agent state mutations.
- `test_threat_intel.py` — Validates VirusTotal & AbuseIPDB client + mock modes.
- `test_simulator.py` — Verifies 7 log sources and 8 attack scenario generators.
- `test_websocket.py` — Tests real-time broadcasting and listener management.

---

## 🛠️ Step-by-Step Installation & Running Guide

### 1. Environment Setup
Ensure Python 3.11+ and Node.js 18+ are installed.

```powershell
# Navigate to backend
cd backend

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Backend Configuration (`backend/.env`)
```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
GEMINI_API_KEY=
TI_MOCK_MODE=true
ABUSEIPDB_API_KEY=
VIRUSTOTAL_API_KEY=
```

### 3. Run Backend Server
```powershell
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Docs: `http://127.0.0.1:8000/docs`

### 4. Run Frontend Dashboard
```powershell
cd frontend
npm install
npm run dev
```
- React Dashboard: `http://localhost:5173`

---

## 💡 Summary Matrix of Key Concepts

| Layer | Technology / Implementation | Core Value |
|---|---|---|
| **Ingestion & Simulation** | Python `asyncio`, 7 Log Sources, 8 Attack Types | Realistic multi-stage threat generation |
| **Correlation** | Entity Grouping Engine (`correlator.py`) | Reduces alert volume into unified incidents |
| **Detection** | 6 Rules + High Risk MITRE set (`detector.py`) | Identifies critical security breaches |
| **ML Triage** | XGBoost (`ml_engine.py`) | Automated classification (True/Benign/False Positive) |
| **Explainable AI** | SHAP TreeExplainer (`shap_explainer.py`) | Plain-English feature importance reasoning |
| **Agentic AI** | LangGraph Multi-Agent DAG (`orchestrator.py`) | Autonomous 7-stage analyst workflow |
| **SOAR Automation** | 8 Custom Playbooks (`soar/executor.py`) | Instant simulated threat containment |
| **Threat Intel** | VirusTotal & AbuseIPDB (`threat_intel/client.py`) | Live IP reputation scoring with mock fallback |
| **Real-time Streaming** | FastAPI WebSockets (`ws.py`) | Live sub-second UI updates |
| **User Interface** | React + Vite + Custom Glassmorphism CSS | High-impact, wow-factor security operations dashboard |

---
