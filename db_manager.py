import sqlite3

from config import DB_PATH


def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Creates the SQLite tables and indexes if they don't exist."""
    with get_connection() as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS filings (
                docID TEXT PRIMARY KEY,
                secCode TEXT,
                docTypeCode TEXT,
                filerName TEXT,
                date_filed TEXT
            )
        ''')
        c.execute('CREATE INDEX IF NOT EXISTS idx_sec_doc ON filings(secCode, docTypeCode)')
        conn.commit()

def insert_metadata(records: list[tuple[str, ...]]) -> None:
    """Batch inserts API metadata into the database."""
    with get_connection() as conn:
        c = conn.cursor()
        c.executemany('''
            INSERT OR IGNORE INTO filings (docID, secCode, docTypeCode, filerName, date_filed)
            VALUES (?, ?, ?, ?, ?)
        ''', records)
        conn.commit()

def get_yuhos_for_sec_code(sec_code: str) -> list[tuple[str, str, str]]:
    """Fetches all Annual Securities Reports (120) for a given ticker."""
    with get_connection() as conn:
        c = conn.cursor()
        c.execute('''
            SELECT docID, date_filed, filerName 
            FROM filings 
            WHERE secCode = ? AND docTypeCode = '120'
            ORDER BY date_filed DESC
        ''', (sec_code,))
        return c.fetchall()
