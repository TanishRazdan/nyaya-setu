"""LLM integration via llama-cpp-python with lazy loading and demo fallback."""

import logging
from pathlib import Path

from config import (
    DEMO_MODE,
    MAX_TOKENS,
    MODEL_PATH,
    N_CTX,
    N_GPU_LAYERS,
    TEMPERATURE,
    TOP_P,
)
from prompts import build_messages

logger = logging.getLogger(__name__)

_llm = None
_model_available = None


def _should_use_demo() -> bool:
    if DEMO_MODE == "1":
        return True
    if DEMO_MODE == "0":
        return False
    return not Path(MODEL_PATH).is_file()


def _load_model():
    """Load GGUF model once (singleton)."""
    global _llm, _model_available

    if _llm is not None:
        return _llm

    if _should_use_demo():
        _model_available = False
        logger.warning(
            "Model not found at %s — running in demo mode. "
            "Place legal-model.gguf in models/ or set NYAY_DEMO_MODE=0.",
            MODEL_PATH,
        )
        return None

    try:
        from llama_cpp import Llama
    except ImportError as exc:
        _model_available = False
        logger.error("llama-cpp-python not installed: %s", exc)
        return None

    logger.info("Loading model from %s (n_gpu_layers=%s)", MODEL_PATH, N_GPU_LAYERS)
    _llm = Llama(
        model_path=MODEL_PATH,
        n_ctx=N_CTX,
        n_gpu_layers=N_GPU_LAYERS,
        verbose=False,
    )
    _model_available = True
    logger.info("Model loaded successfully.")
    return _llm


def is_model_loaded() -> bool:
    _load_model()
    return _model_available is True


def _demo_response(history: list, user_message: str) -> str:
    """Lightweight responses when GGUF model is unavailable."""
    msg = user_message.lower().strip()
    prior = " ".join(
        (h.get("content") or "").lower()
        for h in history
        if h.get("role") == "user"
    )

    if "article 21" in msg or ("article 21" in prior and any(w in msg for w in ("explain", "simple", "simply", "what"))):
        return (
            "Article 21 of the Indian Constitution guarantees the right to life and personal liberty. "
            "No person shall be deprived of these except according to procedure established by law. "
            "The Supreme Court has expanded it to include dignity, privacy, clean environment, and fair trial.\n\n"
            "Note: I am not a substitute for a licensed advocate."
        )

    if "article 14" in msg:
        return (
            "Article 14 ensures equality before the law and equal protection of laws within India. "
            "The State shall not deny any person equality before the law or equal protection on grounds "
            "of religion, race, caste, sex, or place of birth (with permitted reasonable classification).\n\n"
            "Note: I am not a substitute for a licensed advocate."
        )

    if "fir" in msg:
        return (
            "An FIR (First Information Report) is the first written record when police receive information "
            "about a cognizable offence. It can be filed at the police station, and a copy should be provided "
            "to the complainant. It starts the investigation process.\n\n"
            "Note: I am not a substitute for a licensed advocate."
        )

    if "bail" in msg:
        return (
            "Bail is conditional release of an accused from custody, with assurance they will appear in court. "
            "Types include regular bail (CrPC), anticipatory bail (before arrest), and interim bail. "
            "Courts consider flight risk, evidence tampering, and seriousness of the offence.\n\n"
            "Note: I am not a substitute for a licensed advocate."
        )

    if "case" in msg or "summarize" in msg or "summary" in msg:
        return (
            "**Kesavananda Bharati v. State of Kerala (1973)**\n\n"
            "**Background:** Challenge to constitutional amendments affecting fundamental rights and state power.\n"
            "**Judgment:** Upheld basic structure doctrine — Parliament cannot alter the Constitution's core framework.\n"
            "**Importance:** Limits unlimited amendment power; protects democracy and rights.\n"
            "**Key takeaway:** Basic structure is part of constitutional law in India.\n\n"
            "Note: I am not a substitute for a licensed advocate."
        )

    if "ipc" in msg and "302" in msg:
        return (
            "IPC Section 302 punishes murder with death or imprisonment for life, and fine. "
            "Murder is defined under Section 300 IPC with exceptions in Section 300.\n\n"
            "Note: I am not a substitute for a licensed advocate."
        )

    return (
        "I'm Nyay AI, your Indian legal assistant (demo mode — place `legal-model.gguf` in "
        "`models/` for full LLM answers). Ask about IPC sections, Constitutional articles, "
        "FIR, bail, fundamental rights, or landmark case summaries.\n\n"
        "Note: I am not a substitute for a licensed advocate."
    )


def generate_response(history: list, user_message: str) -> str:
    """Generate assistant reply using chat history and user message."""
    llm = _load_model()

    if llm is None:
        return _demo_response(history, user_message)

    messages = build_messages(history, user_message)

    try:
        result = llm.create_chat_completion(
            messages=messages,
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE,
            top_p=TOP_P,
            stream=False,
        )
        choice = result.get("choices", [{}])[0]
        message = choice.get("message", {})
        text = (message.get("content") or "").strip()
        if text:
            return text
        return "I could not generate a response. Please try rephrasing your question."
    except Exception as exc:
        logger.exception("LLM inference failed: %s", exc)
        return (
            "Sorry, I encountered an error while processing your question. "
            "Please try again in a moment."
        )
