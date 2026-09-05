"""
data/loader.py
--------------
Loads and sanitises the Microsoft Security Incident Prediction CSV.

Usage
-----
    from data.loader import load_alerts
    df = load_alerts()          # returns a clean pandas DataFrame
"""

import os
import logging
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ── Columns required by the downstream pipeline ────────────────────────────
REQUIRED_COLUMNS = [
    "IncidentId",
    "AlertTitle",
    "Category",
    "MitreTechniques",
    "SuspicionLevel",
    "IpAddress",
    "DeviceName",
    "AccountUpn",
    "CountryCode",
    "IncidentGrade",
]

# ── Sensible defaults for missing values ───────────────────────────────────
DEFAULTS = {
    "Category": "Unknown",
    "MitreTechniques": "",
    "SuspicionLevel": 0.0,
    "IpAddress": "",
    "DeviceName": "",
    "AccountUpn": "",
    "CountryCode": "",
    "IncidentGrade": "Unknown",
}


def load_alerts(
    csv_path: str | None = None,
    sample_size: int | None = None,
) -> pd.DataFrame:
    """
    Load the security alert CSV and return a clean DataFrame.

    Parameters
    ----------
    csv_path : str | None
        Absolute or relative path to the CSV file.
        Falls back to DATASET_PATH env variable, then the default location.
    sample_size : int | None
        If > 0, return a random sample of this many rows (reproducible seed).
        Falls back to DATASET_SAMPLE_SIZE env variable.

    Returns
    -------
    pd.DataFrame with exactly the columns in REQUIRED_COLUMNS.

    Raises
    ------
    FileNotFoundError  – if the CSV cannot be located.
    ValueError         – if required columns are missing from the CSV.
    """
    # ── Resolve path ──────────────────────────────────────────────────────
    raw_path_str = csv_path or os.getenv("DATASET_PATH", "data/raw/GUIDE_Train.csv")
    path = Path(raw_path_str)

    if not path.exists():
        backend_base = Path(__file__).resolve().parent.parent
        root_base = backend_base.parent
        if (backend_base / raw_path_str).exists():
            path = backend_base / raw_path_str
        elif (root_base / raw_path_str).exists():
            path = root_base / raw_path_str
        elif (backend_base / "data" / "raw" / "GUIDE_Train.csv").exists():
            path = backend_base / "data" / "raw" / "GUIDE_Train.csv"

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at '{raw_path_str}'. "
            "Place GUIDE_Train.csv in data/raw/ or run: python data/generate_synthetic.py"
        )

    logger.info("Loading dataset from %s …", path)
    df = pd.read_csv(path, low_memory=False)
    logger.info("Loaded %d rows, %d columns", len(df), len(df.columns))

    # ── Validate columns ──────────────────────────────────────────────────
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {missing}\n"
            f"Available columns: {list(df.columns)}"
        )

    # ── Keep only the columns we need ─────────────────────────────────────
    df = df[REQUIRED_COLUMNS].copy()

    # ── Fill missing values ────────────────────────────────────────────────
    for col, default in DEFAULTS.items():
        df[col] = df[col].fillna(default)

    # ── Type coercions ─────────────────────────────────────────────────────
    df["IncidentId"] = df["IncidentId"].astype(int)
    df["SuspicionLevel"] = pd.to_numeric(df["SuspicionLevel"], errors="coerce").fillna(0.0).clip(0.0, 1.0)
    df["AlertTitle"] = df["AlertTitle"].astype(str).str.strip()
    df["IpAddress"] = df["IpAddress"].astype(str).str.strip()
    df["CountryCode"] = df["CountryCode"].astype(str).str.upper().str.strip()

    # ── Optional sampling ─────────────────────────────────────────────────
    n = sample_size if sample_size is not None else int(os.getenv("DATASET_SAMPLE_SIZE", 10000))
    if 0 < n < len(df):
        df = df.sample(n=n, random_state=42).reset_index(drop=True)
        logger.info("Sampled down to %d rows", len(df))

    logger.info("Data loading complete. %d unique incidents.", df["IncidentId"].nunique())
    return df
