# 🏛️ Comprehensive System Architecture Guide
## LLM-Assisted Autonomous SOC Co-Pilot (`PBL_SOC_Copilot`)

---

## 1. 🏗️ High-Level System Architecture Diagram

```mermaid
graph TD
    subgraph "1. DATA & LOG INGESTION LAYER"
        Sim["Log Simulator<br/>(siem/simulator/simulator.py)"]
        Sources["7 Log Sources:<br/>• Authentication (AD/Okta)<br/>• Firewall<br/>• EDR<br/>• DNS<br/>• Cloud Audit (CloudTrail)<br/>• Email Gateway<br/>• Proxy"]
        Scenarios["8 Attack Scenarios:<br/>• Bruteforce<br/>• Lateral Movement<br/>• Ransomware<br/>• Token Theft<br/>• Data Exfiltration<br/>• Privilege Escalation<br/>• Phishing Link<br/>• Cryptomining"]
        Sources --> Sim
        Scenarios --> Sim
        Sim --> AlertStream["Alert Objects Stream"]
    end

    subgraph "2. SIEM CORRELATION & DETECTION ENGINE"
        AlertStream --> Correlator["SIEM Correlator<br/>(siem/correlator/correlator.py)<br/>• Group by IncidentId<br/>• Deduplicate IPs/Devices/Users<br/>• Calculate Max Suspicion"]
        Correlator --> Detector["SIEM Detector<br/>(siem/detector/detector.py)<br/>• 6 Detection Rules<br/>• ML Grade Tagging"]
    end

    subgraph "3. MACHINE LEARNING & EXPLAINABILITY (XAI)"
        Detector --> XGBoost["XGBoost Classifier<br/>(ml/ml_engine.py)<br/>• TruePositive / Benign / FalsePositive"]
        XGBoost --> SHAP["SHAP Explainer<br/>(ml/shap_explainer.py)<br/>• TreeExplainer Feature Importance<br/>• Natural Language Reasoning"]
    end

    subgraph "4. AGENTIC AI PIPELINE (LangGraph DAG)"
        SHAP --> AG1["Incident Manager Agent"]
        AG1 --> AG2["Threat Intel Agent"]
        AG2 --> AG3["Threat Hunter Agent"]
        AG3 --> AG4["MITRE Mapper Agent"]
        AG4 --> AG5["Risk Assessor Agent"]
        AG5 --> AG6["Response Executor Agent"]
        AG6 --> AG7["Report Generator Agent"]
        
        LLM["Unified LLM Client<br/>(agents/llm_client.py)<br/>• Ollama (llama3.1)<br/>• Google Gemini<br/>• Rule Fallback"]
        AG1 -. Queries .-> LLM
        AG2 -. Queries .-> LLM
        AG3 -. Queries .-> LLM
        AG4 -. Queries .-> LLM
        AG5 -. Queries .-> LLM
        AG6 -. Queries .-> LLM
        AG7 -. Queries .-> LLM
    end

    subgraph "5. SOAR AUTOMATED RESPONSE ENGINE"
        AG6 --> SOAR["SOAR Executor<br/>(soar/executor.py)"]
        SOAR --> Playbooks["8 Playbooks:<br/>Bruteforce, Ransomware, Lateral Movement,<br/>Token Theft, Exfiltration, PrivEsc, Phishing, Mining"]
        Playbooks --> Actions["Simulated Containment Actions:<br/>block_ip, disable_user, isolate_device,<br/>revoke_token, quarantine_email, take_snapshot"]
    end

    subgraph "6. FASTAPI & STREAMING SERVER"
        FastAPI["FastAPI REST Routers<br/>(api/routers/*.py)"]
        WS["WebSocket Broadcaster<br/>(websocket/manager.py)"]
        State["Global State Store<br/>(api/state.py)"]
        
        FastAPI --- State
        WS --- State
        Sim -. Broadcast Alerts .-> WS
        AG1 -. Broadcast Progress .-> WS
        AG2 -. Broadcast Progress .-> WS
        AG3 -. Broadcast Progress .-> WS
        AG4 -. Broadcast Progress .-> WS
        AG5 -. Broadcast Progress .-> WS
        AG6 -. Broadcast Progress .-> WS
        AG7 -. Broadcast Progress .-> WS
        SOAR -. Broadcast Step Execution .-> WS
    end

    subgraph "7. FRONTEND DASHBOARD (React + Vite)"
        WS ==> ReactUI["React SPA Dashboard"]
        ReactUI --> Views["Dashboard Pages:<br/>• Dashboard.jsx (Overview & Maps)<br/>• IncidentDetail.jsx (360° Management)<br/>• ThreatsPage.jsx (IP Threat Intel)<br/>• LogsPage.jsx (Real-time Log Viewer)<br/>• MitrePage.jsx (ATT&CK Matrix)<br/>• ArchitecturePage.jsx (System Diagram)"]
    end
```

---

## 2. 🔄 End-to-End Incident Lifecycle (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    participant Sim as Log Simulator
    participant Corr as SIEM Correlator
    participant Det as SIEM Detector
    participant ML as XGBoost & SHAP
    participant LG as LangGraph Agents
    participant SOAR as SOAR Engine
    participant WS as WebSocket Manager
    participant UI as React Dashboard

    Sim->>Corr: Push raw Alert objects (7 sources, 8 attack scenarios)
    Corr->>Corr: Group alerts by IncidentId & aggregate entities (IPs, devices, users)
    Corr->>Det: Send aggregated Incident object
    Det->>ML: Send Incident for triage prediction
    ML-->>Det: Return IncidentGrade (TruePositive) & SHAP explanation dict
    Det->>WS: Broadcast new correlated FlaggedIncident
    WS-->>UI: Real-time UI alert update & toast notification

    UI->>LG: Trigger Multi-Agent Pipeline (or auto-trigger)
    loop LangGraph Agent Execution DAG
        LG->>WS: Broadcast Agent State (RUNNING)
        WS-->>UI: Update Agent Progress Panel (Node spinner)
        LG->>LG: Execute Agent Node Logic (IncidentManager ➔ ThreatIntel ➔ ThreatHunter ➔ MitreMapper ➔ RiskAssessor)
        LG->>WS: Broadcast Agent Results (DONE)
        WS-->>UI: Update Node status to complete
    end

    LG->>SOAR: ResponseExecutor Agent triggers SOAR Playbook
    SOAR->>SOAR: Execute scenario playbook actions (block_ip, isolate_device, disable_user)
    SOAR->>WS: Broadcast playbook step execution events
    WS-->>UI: Update SOAR Playbook execution progress in IncidentDetail view

    LG->>WS: ReportGenerator completes executive report
    WS-->>UI: Render final executive report, attack timeline & analyst recommendations
```

---

## 3. 🤖 LangGraph Multi-Agent Orchestration DAG

The multi-agent system uses a directed graph to process incidents through specialized domain experts:

```mermaid
graph LR
    Start([Incident Ingested]) --> IM["1. IncidentManager Agent<br/>(Ingest incident & SHAP)"]
    IM --> TI["2. ThreatIntel Agent<br/>(AbuseIPDB & VirusTotal IP lookup)"]
    TI --> TH["3. ThreatHunter Agent<br/>(Behavioral IOC scan)"]
    TH --> MM["4. MitreMapper Agent<br/>(Map to ATT&CK matrix)"]
    MM --> RA["5. RiskAssessor Agent<br/>(Calculate 0-100 composite risk)"]
    RA --> RE["6. ResponseExecutor Agent<br/>(Select & run SOAR playbook)"]
    RE --> RG["7. ReportGenerator Agent<br/>(Synthesize markdown report)"]
    RG --> Finish([Pipeline Complete / WS Broadcast])

    classDef agent fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#f8fafc;
    classDef startend fill:#0f172a,stroke:#22c55e,stroke-width:2px,color:#22c55e;
    
    class IM,TI,TH,MM,RA,RE,RG agent;
    class Start,Finish startend;
```

---

## 4. ⚡ SOAR Execution & Containment Lifecycle

```mermaid
graph TD
    Incident[Flagged Incident] --> ScenarioCheck{Scenario Type?}

    ScenarioCheck -->|bruteforce| PB1["BruteForce Playbook"]
    ScenarioCheck -->|ransomware| PB2["Ransomware Playbook"]
    ScenarioCheck -->|lateral_movement| PB3["Lateral Movement Playbook"]
    ScenarioCheck -->|token_theft| PB4["Token Theft Playbook"]
    ScenarioCheck -->|data_exfiltration| PB5["Exfiltration Playbook"]
    ScenarioCheck -->|privilege_escalation| PB6["PrivEsc Playbook"]
    ScenarioCheck -->|phishing_link| PB7["Phishing Link Playbook"]
    ScenarioCheck -->|cryptomining| PB8["Cryptomining Playbook"]

    PB1 --> Act1["1. block_ip(Attacker IP)"]
    Act1 --> Act2["2. disable_user(Target User)"]
    Act2 --> Act3["3. force_password_reset(Target User)"]
    Act3 --> Act4["4. create_ticket(Incident ID)"]

    PB2 --> RAct1["1. isolate_device(Infected Host)"]
    RAct1 --> RAct2["2. take_snapshot(Forensic Disk)"]
    RAct2 --> RAct3["3. block_ip(C2 Server IP)"]
    RAct3 --> RAct4["4. disable_user(Compromised Account)"]

    Act4 --> Result[Playbook Result Logged & WS Broadcasted]
    RAct4 --> Result
```

---

## 5. 🗂️ Component & Code Mapping Matrix

| Architectural Layer | Core Responsibility | Technologies Used | Primary Code Files |
|---|---|---|---|
| **Log Simulator** | Generates realistic synthetic security alerts across 7 log sources & 8 attack scenarios | Python `asyncio`, `random`, Pydantic | [`backend/siem/simulator/simulator.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/siem/simulator/simulator.py) |
| **SIEM Correlator** | Groups alerts into incidents by `IncidentId` & deduplicates entities (IPs, Hosts, Users) | Python `collections.defaultdict` | [`backend/siem/correlator/correlator.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/siem/correlator/correlator.py) |
| **SIEM Detector** | Applies 6 detection rules & attaches ML predictions | Rule-based engine, MITRE technique sets | [`backend/siem/detector/detector.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/siem/detector/detector.py) |
| **ML Inference** | Classifies incidents into TruePositive / BenignPositive / FalsePositive | XGBoost Classifier, NumPy vector mapping | [`backend/ml/ml_engine.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/ml/ml_engine.py) |
| **Explainable AI (XAI)** | Calculates exact game-theoretic feature attributions & plain-English reasoning | `shap.TreeExplainer` | [`backend/ml/shap_explainer.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/ml/shap_explainer.py) |
| **Agentic AI Orchestrator** | Coordinates 7 specialized agents sequentially via a shared state | LangGraph `StateGraph` | [`backend/agents/orchestrator.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/agents/orchestrator.py) |
| **LLM Client** | Provides unified interface to Ollama and Google Gemini | Ollama (`llama3.1`), Google Gemini, httpx | [`backend/agents/llm_client.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/agents/llm_client.py) |
| **SOAR Engine** | Selects & executes automated response playbooks | Custom Playbook Classes, Action Handlers | [`backend/soar/executor.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/soar/executor.py) |
| **Threat Intelligence** | Enriches external IPs with reputation scores | AbuseIPDB API v2, VirusTotal API v3, Mock Fallback | [`backend/siem/threat_intel/client.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/siem/threat_intel/client.py) |
| **REST & WS Server** | Exposes REST API endpoints & broadcasts real-time events | FastAPI, Uvicorn, WebSockets | [`backend/api/main.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/api/main.py), [`backend/websocket/manager.py`](file:///d:/Me/Projects/PBL_SOC_Copilot/backend/websocket/manager.py) |
| **Frontend Dashboard** | Renders 360° incident detail view, live graphs, and interactive AI chat | React 18, Vite, Lucide Icons, Custom CSS | [`frontend/src/pages/IncidentDetail.jsx`](file:///d:/Me/Projects/PBL_SOC_Copilot/frontend/src/pages/IncidentDetail.jsx), [`frontend/src/pages/Dashboard.jsx`](file:///d:/Me/Projects/PBL_SOC_Copilot/frontend/src/pages/Dashboard.jsx) |

---
