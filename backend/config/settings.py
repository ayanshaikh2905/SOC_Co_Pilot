"""
config/settings.py
------------------
Centralised settings loaded from .env using pydantic-settings pattern.
All modules import from here — never read os.getenv directly.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # ── LLM ──────────────────────────────────────────────────
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")          # "ollama" | "gemini"
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    # ── Threat Intelligence ───────────────────────────────────
    VIRUSTOTAL_API_KEY: str = os.getenv("VIRUSTOTAL_API_KEY", "")
    ABUSEIPDB_API_KEY: str = os.getenv("ABUSEIPDB_API_KEY", "")
    TI_MOCK_MODE: bool = os.getenv("TI_MOCK_MODE", "false").lower() == "true"

    # ── Data ─────────────────────────────────────────────────
    DATASET_PATH: str = os.getenv("DATASET_PATH", "data/raw/GUIDE_Train.csv")
    DATASET_SAMPLE_SIZE: int = int(os.getenv("DATASET_SAMPLE_SIZE", "10000"))

    # ── API ──────────────────────────────────────────────────
    API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))

    # ── Auth ─────────────────────────────────────────────────
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-secret-change-in-prod")

    # ── Simulation ────────────────────────────────────────────
    SIM_INTERVAL_MIN: float = float(os.getenv("SIM_INTERVAL_MIN", "1.0"))
    SIM_INTERVAL_MAX: float = float(os.getenv("SIM_INTERVAL_MAX", "3.0"))
    SIM_ATTACK_PROBABILITY: float = float(os.getenv("SIM_ATTACK_PROBABILITY", "0.30"))


    # ── Database & Persistence ────────────────────────────────
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

settings = Settings()
