# EDINET Yuho Fetcher

A two-phase pipeline that downloads Annual Securities Reports (有価証券報告書 / Yuho) as PDFs from Japan's [EDINET API](https://disclosure2.edinet-fsa.go.jp/).

## How It Works

The pipeline runs in two steps:

1. **Sync** — Fetches filing metadata from EDINET for a date range and stores it in a local SQLite database. This is done once (or periodically) and indexes *all* filing types, not just Yuhos.
2. **Download** — Queries the local database for Yuho reports (`docTypeCode = 120`) matching the requested tickers and downloads the PDFs. Only missing files are fetched.

```
main.py  (CLI)
├── sync     → sync_metadata.py → EDINET API → SQLite DB
└── download → fetch_pdfs.py    → SQLite DB  → PDF files
```

## Setup

**Requirements:** Python 3.8+

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.env` file with your EDINET API key:
   ```
   EDINET_API_KEY=your_api_key_here
   ```
   You can obtain a key from the [EDINET API portal](https://disclosure2.edinet-fsa.go.jp/).

## Usage

### 1. Sync metadata

Pull filing metadata for a date range into the local database:

```bash
python main.py sync --start 2024-06-01 --end 2024-06-30
```

This makes one API call per day in the range. Results are stored in `edinet_metadata.db` and deduplicated automatically on re-runs.

### 2. Download PDFs

Download Yuho PDFs for specific tickers (4-digit codes):

```bash
python main.py download --tickers 7203 6758
```

PDFs are saved to `filings/<ticker>/YYYYMMDD_<docID>.pdf`. A `manifest.json` tracks what has been downloaded to avoid redundant fetches.

## Project Structure

```
├── main.py             CLI entry point (sync / download subcommands)
├── config.py           API key, paths, and constants
├── edinet_client.py    EDINET API calls with retry and timeout handling
├── sync_metadata.py    Phase 1: sync filing metadata into SQLite
├── fetch_pdfs.py       Phase 2: query DB and download missing PDFs
├── db_manager.py       SQLite schema, inserts, and queries
├── manifest.py         JSON manifest for download deduplication
├── requirements.txt    Python dependencies
├── .env                API key (not committed)
├── edinet_metadata.db  Local metadata cache (not committed)
└── filings/            Downloaded PDFs and manifest (not committed)
```

## Rate Limits

The tool respects EDINET's rate limits with built-in delays:

- **1.0 s** between metadata list requests (sync phase)
- **1.5 s** between PDF downloads

Transient server errors (5xx) and network failures are retried up to 3 times with exponential backoff.
