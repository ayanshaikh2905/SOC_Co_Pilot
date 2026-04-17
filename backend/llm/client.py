"""
llm/client.py
-------------
Provider-agnostic LLM client updated to use local Ollama.
Reads OLLAMA_BASE_URL and OLLAMA_MODEL from the environment.

Provides two main interfaces:
1. get_summary(prompt) -> str : for structured JSON one-shot generation
2. stream_chat(messages, incident_id) -> AsyncGenerator : for the Copilot interactive chat
"""

import asyncio
import json
import logging
import os
from typing import AsyncGenerator, Dict, List, Optional

import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:latest") # fallback if 8b is missing

# ── Mock response (fallback) ───────────────────────────────────────────────

def _get_mock_response(message: str = "Ollama is not reachable. This is a mock summary.") -> str:
    return json.dumps({
        "situation_summary": message,
        "confidence_level": "LOW",
        "confidence_justification": "No LLM analysis performed.",
        "most_likely_scenario": "N/A",
        "affected_assets": [],
        "recommended_remediation": [
            "Ensure Ollama is running in the background.",
            "If encountering CUDA errors, verify VRAM or reduce num_ctx.",
            "Check OLLAMA_BASE_URL in .env",
        ],
        "escalation_priority": "P3",
    })

# ── Ollama backend ─────────────────────────────────────────────────────────

async def _check_ollama_status() -> bool:
    """Check if the Ollama server is up and returning OK."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            res = await client.get(f"{OLLAMA_BASE_URL}/")
            if res.status_code != 200:
                logger.warning(f"Ollama checked at {OLLAMA_BASE_URL}/ but returned status {res.status_code}")
            return res.status_code == 200
    except Exception as e:
        logger.warning(f"Ollama status check failed at {OLLAMA_BASE_URL}/: {e}")
        return False

async def get_summary(prompt: str) -> str:
    """
    Send a prompt to Ollama to generate a structured JSON summary.
    If Ollama is down, returns a mock JSON response.
    """
    if not await _check_ollama_status():
        logger.warning(f"Ollama not reachable at {OLLAMA_BASE_URL} — returning mock response.")
        return _get_mock_response()

    # Fallback to model provided by the sys if local user uses a slightly diff tag
    model_name = "llama3.1:8b" if "llama3.1" in OLLAMA_MODEL else OLLAMA_MODEL

    payload = {
        "model": model_name,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_ctx": 1024
        }
    }

    try:
        logger.info(f"Calling Ollama ({model_name}) for summary...")
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")
    except httpx.HTTPStatusError as exc:
        err_msg = ""
        try:
            err_msg = exc.response.json().get("error", str(exc))
        except:
            err_msg = exc.response.text or str(exc)
        logger.error(f"Ollama API error ({exc.response.status_code}): {err_msg}")
        return _get_mock_response(f"Ollama Server Error: {err_msg}")
    except Exception as exc:
        logger.error("Ollama API error: %s", exc)
        return _get_mock_response(f"Internal Error: {exc}")

async def stream_chat(messages: List[Dict[str, str]]) -> AsyncGenerator[str, None]:
    """
    Stream a chat response from Ollama based on conversational history.
    """
    if not await _check_ollama_status():
        yield "Ollama is currently unreachable. Please ensure the local server is running."
        return

    model_name = "llama3.1:8b" if "llama3.1" in OLLAMA_MODEL else OLLAMA_MODEL

    payload = {
        "model": model_name,
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": 0.3,
            "num_ctx": 1024
        }
    }

    try:
        logger.info(f"Ollama Chat Payload: {json.dumps(payload)}")
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("POST", f"{OLLAMA_BASE_URL}/api/chat", json=payload) as response:
                if response.status_code != 200:
                    error_text = await response.aread()
                    logger.error(f"Ollama API Error ({response.status_code}): {error_text.decode()}")
                    yield f"\n\n[Ollama Server Error {response.status_code}: {error_text.decode()}]"
                    return

                async for chunk in response.aiter_lines():
                    if not chunk:
                        continue
                    try:
                        data = json.loads(chunk)
                        if "message" in data and "content" in data["message"]:
                            yield data["message"]["content"]
                    except json.JSONDecodeError:
                        pass
    except Exception as exc:
        logger.error("Ollama Chat API error: %s", exc)
        yield f"\n\n[Error communicating with Ollama: {exc}]"
