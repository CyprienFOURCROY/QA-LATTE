"""Shared settings for the Hugging Face Inference Endpoint scripts.

The token comes from HF_GPU_TOKEN in the repo's .env (never printed)."""
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_NAME = "glm-4-7-flash-qa-latte"      # endpoint name (lowercase, '-', max 32 chars)


def gpu_token() -> str:
    token = dotenv_values(ROOT / ".env").get("HF_GPU_TOKEN")
    if not token:
        raise SystemExit("HF_GPU_TOKEN missing in .env")
    return token
