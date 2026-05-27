# Nyay AI

**Nyay AI** is a context-aware AI legal assistant for Indian law. It remembers conversations, explains IPC sections and constitutional articles, summarizes landmark cases, and delivers legal guidance through a modern chat interface powered by a local LLM.

## Features

- **AI legal chat** — Ask questions and follow-ups with conversational memory
- **Indian legal knowledge** — IPC, Constitution, FIR, bail, fundamental rights
- **Case summarization** — Landmark judgments with structured summaries
- **Modern UI** — Dark theme, chat bubbles, typing indicator, responsive layout
- **Local inference** — [llama-cpp-python](https://github.com/abetlen/llama-cpp-python) with GGUF models

## Project structure

```
nyaya-setu/
├── app.py              # Flask routes
├── config.py           # Environment & model settings
├── llm.py              # llama-cpp integration
├── prompts.py          # System prompt & message builder
├── requirements.txt
├── models/
│   └── legal-model.gguf   # (you provide this file)
├── static/
│   ├── style.css
│   └── script.js
├── templates/
│   └── index.html
└── README.md
```

## Quick start

### 1. Create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

**GPU (CUDA):** For NVIDIA GPU acceleration:

```bash
set CMAKE_ARGS=-DLLAMA_CUDA=on
pip install llama-cpp-python --force-reinstall --no-cache-dir
```

### 3. Add the legal model

Place your Indian legal GGUF model at:

```
models/legal-model.gguf
```

Or set a custom path:

```bash
set NYAY_MODEL_PATH=C:\path\to\your-model.gguf
```

Without a model file, the app runs in **demo mode** with sample legal answers so you can test the UI immediately.

### 4. Run the server

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000)

## API

### `POST /chat`

**Request:**

```json
{
  "message": "Explain Article 14",
  "history": [
    { "role": "user", "content": "What is Article 21?" },
    { "role": "assistant", "content": "Article 21 guarantees..." }
  ]
}
```

**Response:**

```json
{
  "response": "Article 14 guarantees equality before law..."
}
```

### `GET /health`

Returns `{ "status": "ok", "model_loaded": true|false }`.

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NYAY_MODEL_PATH` | `models/legal-model.gguf` | Path to GGUF model |
| `NYAY_N_CTX` | `4096` | Context window |
| `NYAY_MAX_TOKENS` | `1024` | Max tokens per reply |
| `NYAY_N_GPU_LAYERS` | `-1` | GPU layers (-1 = all) |
| `NYAY_DEMO_MODE` | `auto` | `auto`, `1`, or `0` |
| `NYAY_HOST` | `127.0.0.1` | Bind host |
| `NYAY_PORT` | `5000` | Bind port |

## Disclaimer

Nyay AI is for educational purposes only. It is **not** a substitute for advice from a licensed advocate. Always consult a qualified lawyer for specific legal matters.

## Future scope

- Voice support, PDF analysis, regional languages
- User authentication and persistent database memory
- RAG pipeline and court judgment search
