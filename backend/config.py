import os
from pathlib import Path

from dotenv import load_dotenv

# project root
BASE_DIR = Path(__file__).resolve().parent.parent

# load environment values
load_dotenv(BASE_DIR / ".env")

# ollama config
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

# mongodb config
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "bd48")
