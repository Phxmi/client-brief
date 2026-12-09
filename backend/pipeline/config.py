import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

CLIENT_NAME = "Teratai Digital Bank"
CLIENT_DESCRIPTION = (
    "a Malaysian digital bank (customers call it Teratai or Bank Teratai). "
    "It is NOT the Pesta Teratai lotus festival, Restoran Teratai, or Teratai FC."
)

MODEL = os.getenv("ANTHROPIC_MODEL")
MAX_WORKERS = int(os.getenv("PIPELINE_WORKERS", "6"))
PROMPT_VERSION = "v2"
PRICING_PER_MTOK = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "long_input": 0.50, "long_output": 2.50},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "long_input": 2.00, "long_output": 10.00},
}
LONG_CONTEXT_THRESHOLD = 100_000

DATA_DIR = ROOT / "data"
ARTICLES_PATH = DATA_DIR / "articles.json"
CACHE_DIR = DATA_DIR / "cache"
OUTPUT_DIR = DATA_DIR / "output"
