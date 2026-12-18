from pandas._libs.tslibs.offsets import YearBegin
from zakwan_agent.storage.seed import DB_PATH
import sqlite3
from contextlib import contextmanager
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "company.db"



@contextmanager
def get_connection():
    """Provide a SQLite connection with row access and automatic transaction handling."""

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA forign_key = ON")

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()