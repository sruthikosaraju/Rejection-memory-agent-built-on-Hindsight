import os

from dotenv import load_dotenv

load_dotenv()

# Hindsight Cloud: copy the API URL and key from the Cloud dashboard into .env.
# Self-hosted default is http://localhost:8888.
HINDSIGHT_BASE_URL = os.getenv("HINDSIGHT_BASE_URL", "http://localhost:8888")
HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")

# How many drafts the agent may try per task before we give up.
MAX_ATTEMPTS = 4
# Run reflect (consolidate rejections into rules) every N tasks.
REFLECT_EVERY = 3
