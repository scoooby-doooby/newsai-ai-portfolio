"""Configurable models and local-only secret handling."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=False)
LABEL_MODEL = os.getenv("GROQ_LABEL_MODEL", "openai/gpt-oss-20b")
BRIEF_MODEL = os.getenv("GROQ_BRIEF_MODEL", "openai/gpt-oss-120b")
BATCH_SIZE = 25
MAX_ROWS = 500
CATEGORIES = ("Politics", "Business", "Technology", "Sports", "Entertainment", "Health", "Other")
REQUIRED_COLUMNS = ("headline", "snippet", "source", "date")
PROMPT_DIR = ROOT / "prompts"


def get_api_key():
    try:
        import streamlit as st
        secret = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret = ""
    key = str(secret or os.getenv("GROQ_API_KEY", "")).strip()
    return "" if not key or key.lower() == "your_key_here" else key
