"""Download Indian legal GGUF model from Hugging Face."""

from pathlib import Path

from huggingface_hub import hf_hub_download

REPO = "invincibleambuj/Ambuj-Tripathi-Llama-3.1-8B-IndianLegal-GGUF"
FILENAME = "meta-llama-3.1-8b-instruct.Q4_K_M.gguf"
TARGET = Path(__file__).parent / "models" / "legal-model.gguf"


def main():
    print("Downloading Indian legal model (~4.9 GB). This may take 15–30+ minutes...")
    path = hf_hub_download(
        repo_id=REPO,
        filename=FILENAME,
        local_dir=str(TARGET.parent),
    )
    src = Path(path)
    if TARGET.exists():
        TARGET.unlink()
    if src.name != TARGET.name:
        src.rename(TARGET)
    print(f"Ready: {TARGET} ({TARGET.stat().st_size / 1e9:.2f} GB)")


if __name__ == "__main__":
    main()
