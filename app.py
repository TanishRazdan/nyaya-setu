"""Nyay AI — Flask application entry point."""

import logging

from flask import Flask, jsonify, render_template, request

from config import DEBUG, HOST, PORT
from llm import generate_response, is_model_loaded

logging.basicConfig(
    level=logging.DEBUG if DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model_loaded": is_model_loaded()})


@app.route("/chat", methods=["POST"])
def chat():
    """
    POST /chat
    Body: {"message": "...", "history": [{"role": "user"|"assistant", "content": "..."}]}
    """
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not message:
        return jsonify({"error": "Message is required."}), 400

    if not isinstance(history, list):
        return jsonify({"error": "History must be an array."}), 400

    # Sanitize history entries
    clean_history = []
    for item in history:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role", "")).lower()
        content = str(item.get("content", "")).strip()
        if role in ("user", "assistant") and content:
            clean_history.append({"role": role, "content": content})

    response_text = generate_response(clean_history, message)
    return jsonify({"response": response_text})


if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=DEBUG)
