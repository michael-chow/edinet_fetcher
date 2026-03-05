import time
from datetime import datetime, timedelta
from edinet_client import get_document_list
from db_manager import insert_metadata, init_db

def sync_dates(start_date, end_date):
    """Fetches EDINET metadata for a date range and saves it to SQLite."""
    init_db()
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    current_dt = start_dt
    
    print(f"Syncing EDINET metadata from {start_date} to {end_date} into local DB...")
    
    while current_dt <= end_dt:
        date_str = current_dt.strftime("%Y-%m-%d")
        print(f"  Fetching metadata for {date_str}...")
        
        docs = get_document_list(date_str)
        records = []
        for doc in docs:
            records.append((
                doc.get("docID"),
                doc.get("secCode"),
                doc.get("docTypeCode"),
                doc.get("filerName"),
                date_str
            ))
        
        if records:
            insert_metadata(records)
        
        time.sleep(1.0)
        current_dt += timedelta(days=1)
    
    print("Sync complete!")
