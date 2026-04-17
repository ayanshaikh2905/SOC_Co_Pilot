"""
llm/parser.py
-------------
Parses the raw JSON text from the LLM into a validated LLMSummary object.

SOC Concept
-----------
LLM output is never guaranteed to be perfectly formed JSON.  A robust
parser with graceful fallback ensures the pipeline never crashes due to
LLM quirks, while still surfacing whatever useful content was returned.

Usage
-----
    from llm.parser import parse_llm_response, LLMSummary
    summary = parse_llm_response(raw_json_text)
"""

import json
import logging
import re
from typing import Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class LLMAsset(BaseModel):
    asset_type: str
    asset_id: str

class LLMSummary(BaseModel):
    """
    Structured output from the LLM summarization step.
    Maps 1:1 to the JSON schema in llm/prompt_builder.py.
    """

    situation_summary: str = Field(
        default="Summary unavailable.",
        description="Factual 1-3 sentence description of the incident",
    )
    confidence_level: str = Field(
        default="LOW",
        description="LOW | MEDIUM | HIGH",
    )
    confidence_justification: str = Field(
        default="",
        description="One-sentence explanation of confidence rating",
    )
    most_likely_scenario: str = Field(
        default="Insufficient data to determine.",
        description="Most probable attack scenario given the evidence",
    )
    affected_assets: list[LLMAsset] | list[str] = Field(
        default_factory=list,
        description="IPs, devices, or accounts most at risk",
    )
    recommended_remediation: list[str] = Field(
        default_factory=list,
        description="Ordered list of actionable remediation steps",
    )
    escalation_priority: str = Field(
        default="P3",
        description="P1=immediate | P2=within 4h | P3=routine",
    )
    parse_error: Optional[str] = Field(
        default=None,
        description="Set if the LLM response could not be parsed cleanly",
    )


def _extract_json(raw: str) -> str:
    """
    Strip markdown code fences and find the first {...} JSON object.
    Handles cases where the LLM wraps JSON in ```json ... ``` blocks.
    """
    # Remove markdown fences
    raw = re.sub(r"```(?:json)?\s*", "", raw).strip()
    raw = re.sub(r"```\s*$", "", raw).strip()

    # Find outermost {…} block
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end != -1 and end > start:
        return raw[start : end + 1]
    return raw


def parse_llm_response(raw: str) -> LLMSummary:
    """
    Parse the raw LLM text response into a LLMSummary Pydantic model.

    Strategy:
    1. Try to parse as clean JSON.
    2. If that fails, attempt to extract JSON from within the text.
    3. If still unparseable, return a partial summary with the raw text
       in situation_summary and a parse_error note.

    Parameters
    ----------
    raw : str
        Raw text string returned by llm.client.get_summary()

    Returns
    -------
    LLMSummary — always returns a valid object, never raises.
    """
    if not raw or not raw.strip():
        return LLMSummary(
            situation_summary="No response received from LLM.",
            parse_error="Empty response from LLM.",
        )

    # Attempt 1: direct JSON parse
    try:
        data = json.loads(raw)
        return LLMSummary(**data)
    except (json.JSONDecodeError, Exception):
        pass

    # Attempt 2: extract JSON substring and parse
    try:
        extracted = _extract_json(raw)
        data = json.loads(extracted)
        return LLMSummary(**data)
    except (json.JSONDecodeError, Exception):
        pass

    # Attempt 3: graceful degradation — expose raw text as summary
    logger.warning("Could not parse LLM response as JSON; falling back to raw text.")
    truncated = raw[:1000] + ("…" if len(raw) > 1000 else "")
    return LLMSummary(
        situation_summary=truncated,
        parse_error="LLM response was not valid JSON. Raw text stored in situation_summary.",
    )
