"""Centralized configuration loaded from environment variables / .env file."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Settings:
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
    chroma_path: Path = Path(os.getenv("CHROMA_PATH", str(PROJECT_ROOT / "chroma_db")))
    chroma_collection: str = os.getenv("CHROMA_COLLECTION", "acme_chem_docs")
    data_dir: Path = Path(os.getenv("DATA_DIR", str(PROJECT_ROOT / "data")))
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    llm_request_timeout: float = float(os.getenv("LLM_REQUEST_TIMEOUT", "120"))
    top_k: int = int(os.getenv("TOP_K", "5"))
    admin_password_hash: str = os.getenv("ADMIN_PASSWORD_HASH", "")


SETTINGS = Settings()


# Document categories used for metadata-based retrieval filters.
DOC_TYPES = ["policies", "faqs", "onboarding", "announcements"]

# Friendly labels shown in the Streamlit quick-start buttons.
CATEGORY_LABELS = {
    "policies": ("Ask about policies", "问公司政策"),
    "faqs": ("Ask about IT/HR FAQ", "问 IT / HR 常见问题"),
    "onboarding": ("Ask about onboarding", "问入职流程"),
    "announcements": ("Ask about recent announcements", "问最近公告"),
}

LANGUAGE_CHOICES = ["en", "zh", "mixed"]
