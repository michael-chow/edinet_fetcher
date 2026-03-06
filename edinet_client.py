import os
import time
from typing import Any

import requests
from requests.exceptions import RequestException

from config import BASE_URL, EDINET_API_KEY, filing_path

MAX_RETRIES = 3
RETRY_BACKOFF = 2  # seconds, doubled each retry
REQUEST_TIMEOUT = (10, 30)  # (connect, read) in seconds


def _request_with_retries(method_kwargs: dict[str, Any], description: str) -> requests.Response:
    """Executes a requests.get() with exponential-backoff retries."""
    last_exception = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(**method_kwargs)
            if response.status_code in (500, 502, 503, 504):
                print(f"[!] {description}: server error {response.status_code} (attempt {attempt}/{MAX_RETRIES})")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_BACKOFF * (2 ** (attempt - 1)))
                    continue
            return response
        except RequestException as e:
            last_exception = e
            print(f"[!] {description}: {e} (attempt {attempt}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BACKOFF * (2 ** (attempt - 1)))
    raise last_exception


def get_document_list(date_str: str) -> list[dict[str, Any]]:
    """Fetches the metadata list of all documents filed on a specific date."""
    url = f"{BASE_URL}/documents.json"
    params = {
        "date": date_str,
        "type": 2,
        "Subscription-Key": EDINET_API_KEY
    }

    try:
        response = _request_with_retries(
            {"url": url, "params": params, "timeout": REQUEST_TIMEOUT},
            f"Fetching list for {date_str}",
        )
    except RequestException as e:
        print(f"[!] Giving up on document list for {date_str}: {e}")
        return []

    if response.status_code != 200:
        print(f"[!] Error fetching list for {date_str}: {response.status_code} - {response.text}")
        return []

    data = response.json()
    return data.get("results", [])


def download_pdf(doc_id: str, ticker: str, date_filed: str) -> bool:
    """Downloads and saves the PDF for a specific document ID."""
    url = f"{BASE_URL}/documents/{doc_id}"
    params = {
        "type": 2,
        "Subscription-Key": EDINET_API_KEY
    }

    try:
        response = _request_with_retries(
            {"url": url, "params": params, "stream": True, "timeout": REQUEST_TIMEOUT},
            f"Downloading PDF {doc_id}",
        )
    except RequestException as e:
        print(f"[!] Giving up on PDF download for {doc_id}: {e}")
        return False

    if response.status_code != 200:
        print(f"[!] Failed to download PDF for {doc_id} (Status: {response.status_code})")
        return False

    filepath = filing_path(ticker, date_filed, doc_id)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    return True
