"""
agents/llm_client.py
---------------------
Shared LLM client for all agents.

Supports:
  - Ollama (local, default)
  - Google Gemini (cloud, fallback)

Uses the config/settings.py provider selection.
All agents call ask() — never import LLM libraries directly.
"""

import logging
from config.settings import settings

logger = logging.getLogger(__name__)


def ask(prompt: str, system: str = "", temperature: float = 0.3) -> str:
    """
    Send a prompt to the configured LLM and return the response text.

    Parameters
    ----------
    prompt      : str — The user/task prompt
    system      : str — Optional system instruction
    temperature : float — Creativity (0 = deterministic, 1 = creative)

    Returns
    -------
    str — LLM response text
    """
    provider = settings.LLM_PROVIDER.lower()

    if provider == "ollama":
        return _ask_ollama(prompt, system, temperature)
    elif provider == "gemini":
        return _ask_gemini(prompt, system, temperature)
    else:
        logger.warning(f"Unknown LLM provider '{provider}', falling back to Ollama")
        return _ask_ollama(prompt, system, temperature)


def _ask_ollama(prompt: str, system: str, temperature: float) -> str:
    """Call Ollama local model with dynamic model detection fallback."""
    try:
        import os
        # Prevent CUDA driver stack overflow crashes on Windows when GPU drivers are uninitialized
        if "CUDA_VISIBLE_DEVICES" not in os.environ:
            os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

        import ollama as ollama_client

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        # Determine target model dynamically if configured model is not found
        target_model = settings.OLLAMA_MODEL
        try:
            installed = ollama_client.list()
            raw_models = installed.get("models", []) if isinstance(installed, dict) else (getattr(installed, "models", []) if hasattr(installed, "models") else [])
            models_list = [getattr(m, "model", m.get("name", "") if isinstance(m, dict) else str(m)) for m in raw_models]
            
            if models_list:
                if target_model not in models_list:
                    # Match prefix (e.g. "llama3" matches "llama3:latest")
                    matched = next((m for m in models_list if target_model in m or m.startswith(target_model)), None)
                    if matched:
                        target_model = matched
                    else:
                        target_model = models_list[0]
                        logger.info(f"Ollama model '{settings.OLLAMA_MODEL}' not found. Auto-selecting installed model '{target_model}'")
        except Exception as list_err:
            logger.warning(f"Ollama list check: {list_err}")

        response = ollama_client.chat(
            model=target_model,
            messages=messages,
            options={"temperature": temperature},
        )
        return response["message"]["content"].strip()

    except Exception as e:
        logger.error(f"Ollama call failed: {e}")
        return f"[LLM Error — Ollama unavailable: {e}]"


def _ask_gemini(prompt: str, system: str, temperature: float) -> str:
    """Call Google Gemini API."""
    try:
        import google.generativeai as genai

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            system_instruction=system if system else None,
        )
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(temperature=temperature),
        )
        return response.text.strip()

    except Exception as e:
        logger.error(f"Gemini call failed: {e}")
        # Graceful fallback to Ollama
        logger.info("Falling back to Ollama...")
        return _ask_ollama(prompt, system, temperature)
