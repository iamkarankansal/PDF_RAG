"""Central settings, read from environment variables (or a .env file).

Defaults match the VS Code dev container, so local dev keeps working
without any extra config. Override them in production.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

_ROOT = Path(__file__).resolve().parent.parent
# Project-root .env first, then the older app/queue/.env for backwards compatibility.
load_dotenv(_ROOT / ".env")
load_dotenv(_ROOT / "app" / "queue" / ".env")

# Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")

# Infrastructure
MONGO_URI = os.getenv("MONGO_URI", "mongodb://admin:admin@mongo:27017")
MONGO_DB = os.getenv("MONGO_DB", "mydb")
REDIS_URL = os.getenv("REDIS_URL", "redis://valkey:6379")
QDRANT_URL = os.getenv("QDRANT_URL", "http://qdrant:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY") or None

# Where uploaded PDFs are stored. The API and the worker must share this folder.
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/mnt/uploads")
