import json
import os
from typing import Any

from config import MANIFEST_PATH, OUTPUT_DIR


def load_manifest() -> dict[str, Any]:
    """Loads the deduplication tracking file."""
    if os.path.exists(MANIFEST_PATH):
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_manifest(manifest: dict[str, Any]) -> None:
    """Saves the updated tracking data to disk."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4)
