from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

REQUIRED_ENV_VARS = (
    "LLM_API_TYPE",
    "LLM_MODEL",
    "LLM_BASE_URL",
    "LLM_API_KEY",
)


def load_project_env(project_dir: Path) -> None:
    env_path = project_dir / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=False)


def ensure_required_env_vars() -> None:
    missing = [name for name in REQUIRED_ENV_VARS if not os.getenv(name)]
    if missing:
        missing_text = ", ".join(missing)
        raise RuntimeError(
            "Missing environment variables: "
            f"{missing_text}. Copy .env.example to .env and fill in your model config."
        )
