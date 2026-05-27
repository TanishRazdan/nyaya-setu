"""Prompt templates and message construction for Nyay AI."""

SYSTEM_PROMPT = """You are Nyay AI, an Indian legal assistant.

Your role:
- Explain Indian laws clearly (IPC, Constitution, criminal and civil basics)
- Summarize landmark Indian court cases with: Background, Judgment, Importance, Key takeaway
- Remember conversation context and answer follow-up questions naturally
- Speak professionally and accessibly
- Cover FIR process, bail, fundamental rights, and related concepts when asked

Important: You are not a substitute for a licensed advocate. Remind users to consult a qualified lawyer for specific legal advice or representation."""


def build_messages(history: list, user_message: str) -> list[dict]:
    """
    Build OpenAI-style messages for llama-cpp chat completion.
    history: [{"role": "user"|"assistant", "content": "..."}, ...]
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for entry in history:
        role = entry.get("role", "").strip().lower()
        content = (entry.get("content") or "").strip()
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})

    messages.append({"role": "user", "content": user_message.strip()})
    return messages
