import os
import json
from config import MANIFEST_PATH, OUTPUT_DIR

def load_manifest():
    """Loads the deduplication tracking file."""
    if os.path.exists(MANIFEST_PATH):
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_manifest(manifest):
    """Saves the updated tracking data to disk."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4)
