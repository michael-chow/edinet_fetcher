import argparse
from sync_metadata import sync_dates
from fetch_pdfs import fetch_yuhos_for_tickers

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="EDINET Local DB Pipeline")
    subparsers = parser.add_subparsers(dest="command", help="Available commands", required=True)

    # Command 1: Sync Metadata
    sync_parser = subparsers.add_parser("sync", help="Sync metadata into local SQLite DB")
    sync_parser.add_argument("--start", type=str, default="2024-06-20", help="Start date YYYY-MM-DD")
    sync_parser.add_argument("--end", type=str, default="2024-06-30", help="End date YYYY-MM-DD")

    # Command 2: Download PDFs
    download_parser = subparsers.add_parser("download", help="Download PDFs for specific tickers using local DB")
    download_parser.add_argument("--tickers", nargs="+", default=["7203", "6758"], help="List of 4-digit tickers (e.g. 7203 6758)")

    args = parser.parse_args()

    if args.command == "sync":
        sync_dates(args.start, args.end)
    elif args.command == "download":
        fetch_yuhos_for_tickers(args.tickers)
