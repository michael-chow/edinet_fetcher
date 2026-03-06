import os
import time
from db_manager import get_yuhos_for_sec_code, init_db
from edinet_client import download_pdf
from manifest import load_manifest, save_manifest
from config import filing_path

def fetch_yuhos_for_tickers(tickers: list[str]) -> None:
    """Queries the local SQLite DB for Yuhos and downloads missing PDFs."""
    init_db()
    manifest = load_manifest()
    
    print(f"Querying local DB for tickers: {', '.join(tickers)}...\n")
    
    for ticker in tickers:
        sec_code = f"{ticker}0"  # Convert 4-digit ticker to EDINET's 5-digit format
        results = get_yuhos_for_sec_code(sec_code)
        
        if not results:
            print(f"[-] No Yuhos found in local DB for {ticker}.")
            continue
            
        print(f"[*] Found {len(results)} Yuhos for {ticker}. Processing...")
        
        for doc_id, date_filed, filer_name in results:
            if doc_id in manifest:
                print(f"  [-] Skipping {doc_id} ({date_filed}) - Already in manifest")
                continue
                
            expected_path = filing_path(ticker, date_filed, doc_id)
            
            if os.path.exists(expected_path):
                print(f"  [-] Skipping {doc_id} ({date_filed}) - File on disk. Updating manifest...")
                manifest[doc_id] = {
                    "ticker": ticker,
                    "date_filed": date_filed,
                    "company_name": filer_name,
                    "filepath": expected_path
                }
                save_manifest(manifest)
                continue

            print(f"  [+] Downloading {doc_id} ({date_filed}) for {filer_name}...")
            success = download_pdf(doc_id, ticker, date_filed)
            
            if success:
                manifest[doc_id] = {
                    "ticker": ticker,
                    "date_filed": date_filed,
                    "company_name": filer_name,
                    "filepath": expected_path
                }
                save_manifest(manifest)
                
                time.sleep(1.5) # Respect EDINET download rate limit
    
    print("\nFinished processing all requested tickers.")
