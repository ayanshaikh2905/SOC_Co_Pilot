# 🛡️ LLM-Assisted SOC Co-Pilot

An academic LLM-powered Security Operations Center (SOC) Co-Pilot that ingests Microsoft Security Incident data, correlates alerts into incidents, applies realistic detection rules, and generates analyst-ready summaries using a local Ollama instance (Llama 3.1).

## Architecture

```
backend/
  api/           → FastAPI backend (REST + Auth)
  data/          → CSV loader + Pydantic alert schema
  engine/        → Ingestor, Correlator, Detector (5 SOC rules)
  llm/           → Ollama client, prompt builder, response parser
  tests/         → Pytest unit + integration tests
frontend/        → React/Vite dashboard (Protected via Google OAuth)
```

## Quick Start

### 1. Setup Backend environment

```powershell
cd d:\Me\Projects\PBL_SOC_Copilot\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure environment

```powershell
# Inside backend/
copy .env.example .env
# Edit .env → set OLLAMA_BASE_URL (defaults to http://localhost:11434)
```

### 3. Add dataset

Place `GUIDE_Train.csv` in `backend/data/raw/` (or use the synthetic generator — see below).

To generate a synthetic sample:
```powershell
# Inside backend/
python data/generate_synthetic.py
```

### 4. Run the API

```powershell
# Inside backend/
uvicorn api.main:app --reload
# Swagger UI → http://127.0.0.1:8000/docs
```

### 5. Run the Frontend

```powershell
cd d:\Me\Projects\PBL_SOC_Copilot\frontend
npm install
npm run dev
# Dashboard → http://localhost:5173
```

### 6. Run Tests

```powershell
# Inside backend/
pytest tests/ -v
```

## Detection Rules

| Rule | Trigger |
|---|---|
| `HIGH_SUSPICION` | Any alert `SuspicionLevel ≥ 0.7` |
| `MULTI_IP` | 3+ unique IPs in one incident |
| `CROSS_DEVICE_ACCOUNT` | Same account on 2+ devices |
| `GEO_ANOMALY` | 2+ countries in one incident |
| `HIGH_RISK_MITRE` | Technique in {T1078, T1110, T1059, T1566, T1071} |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/incidents` | Paginated incident list |
| GET | `/incidents/{id}` | Incident detail + flags |
| GET | `/alerts` | Raw alert list |
| POST | `/incidents/{id}/summarize` | LLM-generated summary |
| POST | `/auth/google` | Verifies Google ID Token & returns JWT |
| GET | `/auth/me` | Returns current user from Bearer JWT |

## Dataset

Microsoft Security Incident Prediction Dataset — key fields used:
`IncidentId`, `AlertTitle`, `Category`, `MitreTechniques`, `SuspicionLevel`, `IpAddress`, `DeviceName`, `AccountUpn`, `CountryCode`, `IncidentGrade`
