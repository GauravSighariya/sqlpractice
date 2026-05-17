# questions_db.py
# Manages SQL questions stored in SQLite (questions.db)
# Questions created here are served alongside the static questions.py sets.

import sqlite3
from pathlib import Path

DB_FILE = "questions.db"

# ─── Schema ──────────────────────────────────────────────────────────────────

def init_db():
    conn = _get_conn()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            difficulty  TEXT    NOT NULL DEFAULT 'Easy',
            topic       TEXT    NOT NULL DEFAULT 'General',
            company     TEXT,
            description TEXT    NOT NULL,
            schema_file TEXT    NOT NULL DEFAULT 'hospital.sql',
            starter_sql TEXT,
            expected_sql TEXT   NOT NULL,
            is_active   INTEGER NOT NULL DEFAULT 1,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# ─── Helpers ──────────────────────────────────────────────────────────────────

def _get_conn():
    conn = sqlite3.connect(DB_FILE, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn

def _row_to_dict(row):
    if row is None:
        return None
    return dict(row)

# ─── CRUD ─────────────────────────────────────────────────────────────────────

def get_all_questions(active_only=False):
    conn = _get_conn()
    if active_only:
        rows = conn.execute(
            'SELECT * FROM questions WHERE is_active=1 ORDER BY id ASC'
        ).fetchall()
    else:
        rows = conn.execute(
            'SELECT * FROM questions ORDER BY id ASC'
        ).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

def get_question(qid: int):
    conn = _get_conn()
    row = conn.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone()
    conn.close()
    return _row_to_dict(row)

def create_question(title, difficulty, topic, company, description,
                    schema_file, starter_sql, expected_sql, is_active=1):
    conn = _get_conn()
    cur = conn.execute(
        '''INSERT INTO questions
           (title, difficulty, topic, company, description,
            schema_file, starter_sql, expected_sql, is_active)
           VALUES (?,?,?,?,?,?,?,?,?)''',
        (title, difficulty, topic, company or None, description,
         schema_file, starter_sql or None, expected_sql, int(is_active))
    )
    new_id = cur.lastrowid
    conn.commit()
    conn.close()
    return new_id

def update_question(qid, title, difficulty, topic, company, description,
                    schema_file, starter_sql, expected_sql, is_active):
    conn = _get_conn()
    conn.execute(
        '''UPDATE questions
           SET title=?, difficulty=?, topic=?, company=?, description=?,
               schema_file=?, starter_sql=?, expected_sql=?, is_active=?,
               updated_at=CURRENT_TIMESTAMP
           WHERE id=?''',
        (title, difficulty, topic, company or None, description,
         schema_file, starter_sql or None, expected_sql, int(is_active), qid)
    )
    conn.commit()
    conn.close()

def delete_question(qid: int):
    conn = _get_conn()
    conn.execute('DELETE FROM questions WHERE id=?', (qid,))
    conn.commit()
    conn.close()

def toggle_active(qid: int):
    conn = _get_conn()
    conn.execute(
        'UPDATE questions SET is_active = 1 - is_active WHERE id=?', (qid,)
    )
    conn.commit()
    conn.close()

def count_questions():
    conn = _get_conn()
    row = conn.execute('SELECT COUNT(*) as c FROM questions').fetchone()
    conn.close()
    return row['c'] if row else 0
