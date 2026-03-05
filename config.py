import os
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

EDINET_API_KEY = os.getenv("EDINET_API_KEY")

if not EDINET_API_KEY:
    raise ValueError("EDINET_API_KEY is missing. Please add it to your .env file.")

BASE_URL = "https://api.edinet-fsa.go.jp/api/v2"
OUTPUT_DIR = "filings"
MANIFEST_PATH = os.path.join(OUTPUT_DIR, "manifest.json")
DB_PATH = "edinet_metadata.db"