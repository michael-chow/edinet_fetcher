import os
from dotenv import load_dotenv

load_dotenv()

EDINET_API_KEY = os.getenv("EDINET_API_KEY")

if not EDINET_API_KEY:
    raise ValueError("EDINET_API_KEY is missing. Please add it to your .env file.")

BASE_URL = "https://api.edinet-fsa.go.jp/api/v2"
OUTPUT_DIR = "filings"
MANIFEST_PATH = os.path.join(OUTPUT_DIR, "manifest.json")
DB_PATH = "edinet_metadata.db"


def filing_path(ticker: str, date_filed: str, doc_id: str) -> str:
    """Returns the canonical on-disk path for a downloaded PDF."""
    date_clean = date_filed.replace("-", "")
    return os.path.join(OUTPUT_DIR, ticker, f"{date_clean}_{doc_id}.pdf")