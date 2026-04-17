"""
engine/ingestor.py
------------------
Converts the raw pandas DataFrame (from data/loader.py) into a list of
validated Alert objects (from data/schema.py).

SOC Concept
-----------
Alert ingestion is the first stage of the SIEM pipeline.  Raw log entries
are normalised and typed so that every downstream component can trust the
data contract.

Usage
-----
    from data.loader import load_alerts
    from engine.ingestor import ingest_alerts

    df = load_alerts()
    alerts = ingest_alerts(df)
"""

import logging
from typing import List

import pandas as pd
from pydantic import ValidationError

from data.schema import Alert

logger = logging.getLogger(__name__)


def ingest_alerts(df: pd.DataFrame) -> List[Alert]:
    """
    Convert a DataFrame of raw alert rows into a typed list of Alert objects.

    Rows that fail Pydantic validation are skipped with a warning rather than
    crashing the pipeline — important in production where data quality varies.

    Parameters
    ----------
    df : pd.DataFrame
        Output of data.loader.load_alerts()

    Returns
    -------
    List[Alert] — validated alert objects ready for correlation.
    """
    alerts: List[Alert] = []
    skipped = 0

    for idx, row in df.iterrows():
        try:
            alert = Alert(
                IncidentId=int(row["IncidentId"]),
                AlertTitle=str(row["AlertTitle"]),
                Category=str(row["Category"]),
                MitreTechniques=str(row["MitreTechniques"]) if row["MitreTechniques"] else None,
                SuspicionLevel=float(row["SuspicionLevel"]),
                IpAddress=str(row["IpAddress"]) if row["IpAddress"] else None,
                DeviceName=str(row["DeviceName"]) if row["DeviceName"] else None,
                AccountUpn=str(row["AccountUpn"]) if row["AccountUpn"] else None,
                CountryCode=str(row["CountryCode"]) if row["CountryCode"] else None,
                IncidentGrade=str(row["IncidentGrade"]),
            )
            alerts.append(alert)
        except (ValidationError, ValueError, KeyError) as exc:
            skipped += 1
            if skipped <= 5:  # log first few failures only to avoid log spam
                logger.warning("Skipping row %s due to validation error: %s", idx, exc)

    if skipped:
        logger.warning("Ingestion complete: %d alerts ingested, %d rows skipped.", len(alerts), skipped)
    else:
        logger.info("Ingestion complete: %d alerts ingested.", len(alerts))

    return alerts
