# database.py
import sqlite3
from pathlib import Path

def get_connection(schema_sql: str):
    conn = sqlite3.connect(":memory:")
    conn.executescript(schema_sql)
    conn.row_factory = sqlite3.Row
    return conn