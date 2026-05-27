"""Application configuration for Nyay AI."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Model path — place your GGUF file at models/legal-model.gguf
MODEL_PATH = os.environ.get(
    "NYAY_MODEL_PATH",
    str(BASE_DIR / "models" / "legal-model.gguf"),
)

# llama-cpp settings
N_CTX = int(os.environ.get("NYAY_N_CTX", "4096"))
MAX_TOKENS = int(os.environ.get("NYAY_MAX_TOKENS", "1024"))
TEMPERATURE = float(os.environ.get("NYAY_TEMPERATURE", "0.7"))
TOP_P = float(os.environ.get("NYAY_TOP_P", "0.9"))
N_GPU_LAYERS = int(os.environ.get("NYAY_N_GPU_LAYERS", "-1"))  # -1 = all layers on GPU

# Flask
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
HOST = os.environ.get("NYAY_HOST", "127.0.0.1")
PORT = int(os.environ.get("NYAY_PORT", "5000"))

# When model file is missing, use rule-based demo responses (set to 0 in production)
DEMO_MODE = os.environ.get("NYAY_DEMO_MODE", "auto")  # auto | 1 | 0
