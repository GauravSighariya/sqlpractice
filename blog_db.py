import sqlite3
import psycopg2
import psycopg2.extras
import os
from datetime import datetime
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

DB_FILE = "blogs.db"
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# --- Public user sessions (separate from admin's cookie-based auth) ---
SESSION_SECRET_KEY = os.getenv("SESSION_SECRET_KEY", "dev-insecure-session-secret-change-me")
SESSION_MAX_AGE_SECONDS = 60 * 60 * 24 * 30  # 30 days
_session_serializer = URLSafeTimedSerializer(SESSION_SECRET_KEY, salt="sqlpractice-user-session")

if os.getenv("VERCEL") == "1" and SESSION_SECRET_KEY == "dev-insecure-session-secret-change-me":
    print("WARNING: SESSION_SECRET_KEY not set in production - sessions are forgeable!")

def create_session_cookie(user_id: int) -> str:
    return _session_serializer.dumps({"uid": user_id})

def verify_session_cookie(token: str):
    if not token:
        return None
    try:
        data = _session_serializer.loads(token, max_age=SESSION_MAX_AGE_SECONDS)
        return data.get("uid")
    except (BadSignature, SignatureExpired):
        return None

# --- SUPABASE HARDCODED CONFIG (Fallback) ---
# Replace these with your actual Supabase details if env vars are not working on Vercel.
# WARNING: Hardcoding credentials is not recommended for public repos.
HC_HOST = "aws-1-ap-northeast-2.pooler.supabase.com"
HC_USER = "postgres.zmnuteaoylcyjfzxwodp"
HC_PASSWORD = "wOqNbbPZXjCa97OV"
HC_PORT = "5432"
HC_DBNAME = "postgres"
# ---------------------------------------------


# Helper to check if we are using Postgres (dynamic check)
def use_postgres():
    # Force Postgres if USE_SUPABASE is set to True, or if host/user are present (likely production)
    use_sb = os.getenv("USE_SUPABASE", "False").lower() == "true"
    has_env = bool(os.getenv("DB_HOST") or os.getenv("POSTGRES_HOST"))
    has_hc = bool(HC_HOST and HC_USER)
    return use_sb or has_env or has_hc

def get_db_connection():
    if use_postgres():
        # Try different environment variable names (some platforms use prefixes)
        host = os.getenv("DB_HOST") or os.getenv("POSTGRES_HOST") or HC_HOST
        user = os.getenv("DB_USER") or os.getenv("POSTGRES_USER") or HC_USER
        password = os.getenv("DB_PASSWORD") or os.getenv("POSTGRES_PASSWORD") or HC_PASSWORD
        port = os.getenv("DB_PORT") or os.getenv("POSTGRES_PORT") or HC_PORT
        dbname = os.getenv("DB_NAME") or os.getenv("POSTGRES_DB") or HC_DBNAME

        if not all([host, user, password, dbname]):
            error_msg = f"Missing Postgres configuration (host={host}, user={user}, password={'***' if password else None}, dbname={dbname})"
            print(error_msg)
            raise Exception(error_msg)

        try:
            conn = psycopg2.connect(
                user=user,
                password=password,
                host=host,
                port=port,
                dbname=dbname
            )
            return conn
        except Exception as e:
            print(f"Failed to connect to Postgres at {host}: {e}")
            raise e
    else:
        # For local development without Supabase, fallback to SQLite is okay 
        # BUT the user wants it compulsory for "blog". 
        # If we are in production (Vercel), we MUST use Postgres.
        if os.getenv("VERCEL") == "1":
             raise Exception("Postgres/Supabase configuration missing on Vercel!")
             
        conn = sqlite3.connect(DB_FILE, timeout=30.0)
        conn.row_factory = sqlite3.Row
        return conn

def query_db(query, args=(), one=False, commit=False):
    """
    Unified helper to execute queries on either SQLite or Postgres.
    Handles placeholder differences (? vs %s) and cursor types.
    """
    conn = get_db_connection()
    # Initialize default result
    res = [] if not commit and not one else None
    success = True
    
    is_pg = use_postgres()
    
    try:
        if is_pg:
            # Postgres: Abstract the placeholders
            # Simple replacement of ? -> %s (safe for these specific parameterized queries)
            query = query.replace('?', '%s')
            
            # Use RealDictCursor to access columns by name (similar to sqlite3.Row)
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(query, args)
            
            if commit:
                conn.commit()
                res = True
            else:
                if one:
                    res = cur.fetchone()
                else:
                    res = cur.fetchall()
            cur.close()
            
        else:
            # SQLite
            cur = conn.execute(query, args)
            if commit:
                conn.commit()
                res = True
            else:
                if one:
                    res = cur.fetchone()
                else:
                    res = cur.fetchall()
                    
    except Exception as e:
        print(f"Database Error ({'Postgres' if is_pg else 'SQLite'}): {e}")
        if commit:
            # Rollback if possible
            try:
                conn.rollback()
            except:
                pass
            res = False # Return False on commit error
        else:
            # For read queries, re-raise or return None? 
            # Re-raising is safer for debugging but might crash. 
            # For read queries, return empty result to avoid crashes
            if commit:
                res = False
            else:
                res = [] if not one else None
            
    finally:
        conn.close()
        
    return res

def init_db():
    if use_postgres():
        init_db_postgres()
    else:
        init_db_sqlite()

def init_db_sqlite():
    conn = sqlite3.connect(DB_FILE, timeout=30.0)
    conn.row_factory = sqlite3.Row
    
    # Create Users Table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_admin BOOLEAN DEFAULT 0,
            full_name TEXT,
            job_title TEXT,
            linkedin_url TEXT,
            website_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Migration for new profile fields
    try:
        conn.execute('SELECT full_name FROM users LIMIT 1')
    except sqlite3.OperationalError:
        try:
             conn.execute('ALTER TABLE users ADD COLUMN full_name TEXT')
             conn.execute('ALTER TABLE users ADD COLUMN job_title TEXT')
             conn.execute('ALTER TABLE users ADD COLUMN linkedin_url TEXT')
             conn.execute('ALTER TABLE users ADD COLUMN website_url TEXT')
        except sqlite3.OperationalError:
             pass

    # Migration for email verification (public signup)
    try:
        conn.execute('SELECT email_verified FROM users LIMIT 1')
    except sqlite3.OperationalError:
        try:
            conn.execute('ALTER TABLE users ADD COLUMN email TEXT')
            conn.execute('ALTER TABLE users ADD COLUMN email_verified BOOLEAN DEFAULT 0')
            conn.execute('ALTER TABLE users ADD COLUMN otp_secret TEXT')
            # Accounts that existed before this feature predate email verification -
            # grandfather them in as verified so nobody gets locked out.
            conn.execute('UPDATE users SET email_verified = 1 WHERE email IS NULL')
        except sqlite3.OperationalError:
            pass
    conn.commit()

    # Create User Progress Table (per-user question-solving tracker for the public dashboard)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            slug TEXT NOT NULL,
            title TEXT NOT NULL,
            topic TEXT,
            difficulty TEXT,
            is_correct BOOLEAN DEFAULT 0,
            first_attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, slug)
        )
    ''')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_user_progress_user_id ON user_progress(user_id)')
    conn.commit()

    # Migration: which QUESTION_SETS key (or "sql75") a solved question belongs to,
    # for per-set completion tracking on the dashboard.
    try:
        conn.execute('SELECT source_set FROM user_progress LIMIT 1')
    except sqlite3.OperationalError:
        try:
            conn.execute('ALTER TABLE user_progress ADD COLUMN source_set TEXT')
        except sqlite3.OperationalError:
            pass
    conn.commit()

    # Create Posts Table
    try:
        conn.execute('SELECT author_id FROM posts LIMIT 1')
    except sqlite3.OperationalError:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                slug TEXT UNIQUE NOT NULL,
                content TEXT NOT NULL,
                published BOOLEAN DEFAULT 0,
                author_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(author_id) REFERENCES users(id)
            )
        ''')
        try:
             conn.execute('ALTER TABLE posts ADD COLUMN author_id INTEGER REFERENCES users(id)')
        except sqlite3.OperationalError:
             pass

    # Create Contact Submissions Table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS contact_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create Question Submissions Table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS question_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            expected_sql TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create Default Admin if no users
    user = conn.execute('SELECT * FROM users LIMIT 1').fetchone()
    if not user:
        hashed = pwd_context.hash("admin123")
        conn.execute('INSERT INTO users (username, password_hash, is_admin) VALUES (?, ?, ?)', 
                     ("admin", hashed, True))
        conn.commit()
    
    conn.commit()
    conn.close()

def init_db_postgres():
    # Postgres DDL
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Users Table
        # Note: Postgres uses SERIAL for auto-increment
        cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                is_admin BOOLEAN DEFAULT FALSE,
                full_name TEXT,
                job_title TEXT,
                linkedin_url TEXT,
                website_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit() # Commit table creation immediately
        
        # Check and Add Columns for Profile (Migration)
        # Postgres 'ALTER TABLE IF EXISTS' or check column
        # To keep it simple, we catch duplicate column errors or use DO block
        for col in ['full_name', 'job_title', 'linkedin_url', 'website_url']:
            try:
                cur.execute(f'ALTER TABLE users ADD COLUMN {col} TEXT')
                conn.commit()
            except psycopg2.errors.DuplicateColumn:
                conn.rollback()
            except Exception as e:
                # If we rolled back, valid connection is needed for next steps?
                # Actually rollback cleans the state.
                conn.rollback()
                # Only print error if it's NOT "column already exists" which psycopg2 catches above hopefully.
                # DuplicateColumn is specific. generic Exception might be "relation does not exist" if previous rollback got us.
                print(f"PG Migrations Error ({col}): {e}")

        # Email verification columns (public signup)
        for col_def in ['email TEXT', 'email_verified BOOLEAN DEFAULT FALSE', 'otp_secret TEXT']:
            try:
                cur.execute(f'ALTER TABLE users ADD COLUMN {col_def}')
                conn.commit()
            except psycopg2.errors.DuplicateColumn:
                conn.rollback()
            except Exception as e:
                conn.rollback()
                print(f"PG Migrations Error ({col_def}): {e}")
        try:
            # Accounts that existed before this feature predate email verification -
            # grandfather them in as verified so nobody gets locked out.
            cur.execute('UPDATE users SET email_verified = TRUE WHERE email IS NULL')
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"PG Migration Error (backfill email_verified): {e}")

        # User Progress Table (per-user question-solving tracker for the public dashboard)
        cur.execute('''
            CREATE TABLE IF NOT EXISTS user_progress (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                slug TEXT NOT NULL,
                title TEXT NOT NULL,
                topic TEXT,
                difficulty TEXT,
                is_correct BOOLEAN DEFAULT FALSE,
                first_attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, slug)
            )
        ''')
        conn.commit()
        try:
            cur.execute('CREATE INDEX IF NOT EXISTS idx_user_progress_user_id ON user_progress(user_id)')
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"PG Index Error (user_progress): {e}")

        try:
            cur.execute('ALTER TABLE user_progress ADD COLUMN source_set TEXT')
            conn.commit()
        except psycopg2.errors.DuplicateColumn:
            conn.rollback()
        except Exception as e:
            conn.rollback()
            print(f"PG Migration Error (user_progress.source_set): {e}")

        # Posts Table
        cur.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                slug TEXT UNIQUE NOT NULL,
                content TEXT NOT NULL,
                published BOOLEAN DEFAULT FALSE,
                author_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(author_id) REFERENCES users(id)
            )
        ''')
        conn.commit() # Commit table creation
        
        # Migration for author_id
        try:
            cur.execute('ALTER TABLE posts ADD COLUMN author_id INTEGER REFERENCES users(id)')
            conn.commit()
        except psycopg2.errors.DuplicateColumn:
            conn.rollback()
        except Exception:
            conn.rollback()

        # Contact Submissions
        cur.execute('''
            CREATE TABLE IF NOT EXISTS contact_submissions (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Question Submissions
        cur.execute('''
            CREATE TABLE IF NOT EXISTS question_submissions (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                expected_sql TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

        # Create Default Admin
        cur.execute('SELECT * FROM users LIMIT 1')
        user = cur.fetchone()
        if not user:
            hashed = pwd_context.hash("admin123")
            cur.execute('INSERT INTO users (username, password_hash, is_admin) VALUES (%s, %s, %s)', 
                         ("admin", hashed, True))
            conn.commit()
            
        conn.commit()
        
    except Exception as e:
        print(f"Postgres Init Error: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()


# --- User Operations ---

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_user(username, password, is_admin=False):
    hashed = get_password_hash(password)
    sql = 'INSERT INTO users (username, password_hash, is_admin) VALUES (?, ?, ?)'
    return query_db(sql, (username, hashed, is_admin), commit=True)

def create_user_pending_verification(username, email, password, otp_secret):
    """Public signup: creates the account with email_verified=False until the
    OTP emailed to them is confirmed via /verify-email."""
    hashed = get_password_hash(password)
    sql = '''
        INSERT INTO users (username, email, password_hash, is_admin, email_verified, otp_secret)
        VALUES (?, ?, ?, ?, ?, ?)
    '''
    return query_db(sql, (username, email, hashed, False, False, otp_secret), commit=True)

def get_user_by_email(email):
    sql = 'SELECT * FROM users WHERE email = ?'
    return query_db(sql, (email,), one=True)

def set_otp_secret(user_id, otp_secret):
    """Used both at signup and to issue a fresh code on resend (invalidates the old one)."""
    sql = 'UPDATE users SET otp_secret = ? WHERE id = ?'
    return query_db(sql, (otp_secret, user_id), commit=True)

def mark_email_verified(user_id):
    sql = 'UPDATE users SET email_verified = ?, otp_secret = NULL WHERE id = ?'
    return query_db(sql, (True, user_id), commit=True)

def reset_password(user_id, new_password):
    """Sets a new password after OTP verification (forgot-password flow).
    Also marks the account verified - proving you received the code at that
    address is at least as strong a proof of email ownership as signup's check."""
    hashed = get_password_hash(new_password)
    sql = 'UPDATE users SET password_hash = ?, otp_secret = NULL, email_verified = ? WHERE id = ?'
    return query_db(sql, (hashed, True, user_id), commit=True)

def update_user_profile(user_id, full_name, job_title, linkedin_url, website_url):
    sql = '''
        UPDATE users 
        SET full_name = ?, job_title = ?, linkedin_url = ?, website_url = ?
        WHERE id = ?
    '''
    return query_db(sql, (full_name, job_title, linkedin_url, website_url, user_id), commit=True)

def get_user_by_username(username):
    sql = 'SELECT * FROM users WHERE username = ?'
    return query_db(sql, (username,), one=True)

def get_user_by_id(user_id):
    sql = 'SELECT * FROM users WHERE id = ?'
    return query_db(sql, (user_id,), one=True)

def get_all_users():
    sql = 'SELECT * FROM users ORDER BY created_at DESC'
    return query_db(sql)

# --- Progress Tracking (public dashboard) ---

def record_progress(user_id, slug, title, topic, difficulty, is_correct, source_set=None):
    """One row per (user, question), upserted on every graded attempt (not just
    correct ones) so 'attempted' is derivable. is_correct only ever flips
    False -> True (never back), so a question once solved stays solved."""
    sql = '''
        INSERT INTO user_progress (user_id, slug, title, topic, difficulty, is_correct, source_set, first_attempted_at, last_attempted_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        ON CONFLICT (user_id, slug) DO UPDATE SET
            title = excluded.title,
            topic = excluded.topic,
            difficulty = excluded.difficulty,
            is_correct = (user_progress.is_correct OR excluded.is_correct),
            source_set = excluded.source_set,
            last_attempted_at = CURRENT_TIMESTAMP
    '''
    return query_db(sql, (user_id, slug, title, topic, difficulty, is_correct, source_set), commit=True)

def get_user_progress(user_id):
    sql = 'SELECT * FROM user_progress WHERE user_id = ? ORDER BY last_attempted_at DESC'
    return query_db(sql, (user_id,))

def get_next_unsolved(user_id):
    """Most recently-attempted question that isn't solved yet, for a
    'continue where you left off' link. None if there isn't one."""
    sql = '''
        SELECT * FROM user_progress
        WHERE user_id = ? AND is_correct = ?
        ORDER BY last_attempted_at DESC LIMIT 1
    '''
    return query_db(sql, (user_id, False), one=True)

def get_user_stats(user_id):
    attempted_row = query_db('SELECT COUNT(*) as c FROM user_progress WHERE user_id = ?', (user_id,), one=True)
    solved_row = query_db('SELECT COUNT(*) as c FROM user_progress WHERE user_id = ? AND is_correct = ?', (user_id, True), one=True)
    attempted = attempted_row["c"] if attempted_row else 0
    solved = solved_row["c"] if solved_row else 0
    success_rate = round((solved / attempted) * 100) if attempted else 0

    def _with_pct(row_attempted, row_solved):
        return round((row_solved / row_attempted) * 100) if row_attempted else 0

    by_difficulty_rows = query_db('''
        SELECT difficulty,
               COUNT(*) as attempted,
               SUM(CASE WHEN is_correct THEN 1 ELSE 0 END) as solved
        FROM user_progress WHERE user_id = ? AND difficulty IS NOT NULL
        GROUP BY difficulty
    ''', (user_id,))
    by_difficulty = {}
    for r in by_difficulty_rows:
        solved_n = int(r["solved"] or 0)
        by_difficulty[r["difficulty"]] = {"attempted": r["attempted"], "solved": solved_n, "pct": _with_pct(r["attempted"], solved_n)}

    by_topic_rows = query_db('''
        SELECT topic,
               COUNT(*) as attempted,
               SUM(CASE WHEN is_correct THEN 1 ELSE 0 END) as solved
        FROM user_progress WHERE user_id = ? AND topic IS NOT NULL
        GROUP BY topic ORDER BY attempted DESC
    ''', (user_id,))
    by_topic = []
    for r in by_topic_rows:
        solved_n = int(r["solved"] or 0)
        by_topic.append({"topic": r["topic"], "attempted": r["attempted"], "solved": solved_n, "pct": _with_pct(r["attempted"], solved_n)})

    return {
        "attempted": attempted, "solved": solved, "success_rate": success_rate,
        "by_difficulty": by_difficulty, "by_topic": by_topic,
    }

def get_set_progress(user_id):
    """Solved/attempted counts per source_set (e.g. 'practice', 'sql75'), for
    per-set completion bars. Rows recorded before source_set existed are
    grouped under None and simply excluded by the caller."""
    rows = query_db('''
        SELECT source_set,
               COUNT(*) as attempted,
               SUM(CASE WHEN is_correct THEN 1 ELSE 0 END) as solved
        FROM user_progress WHERE user_id = ? AND source_set IS NOT NULL
        GROUP BY source_set
    ''', (user_id,))
    return {r["source_set"]: {"attempted": r["attempted"], "solved": int(r["solved"] or 0)} for r in rows}

# --- Post Operations ---

def get_all_posts(published_only=True):
    if published_only:
        sql = '''
            SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
            FROM posts p 
            LEFT JOIN users u ON p.author_id = u.id 
            WHERE p.published = TRUE 
            ORDER BY p.created_at DESC
        '''
    else:
        sql = '''
            SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
            FROM posts p 
            LEFT JOIN users u ON p.author_id = u.id 
            ORDER BY p.created_at DESC
        '''
    # SQLite returns implicit boolean as 1/0, Postgres as True/False.
    # Jinja handles both fine.
    return query_db(sql)

def get_post(post_id):
    sql = '''
        SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
        FROM posts p 
        LEFT JOIN users u ON p.author_id = u.id 
        WHERE p.id = ?
    '''
    return query_db(sql, (post_id,), one=True)

def get_post_by_slug(slug):
    sql = '''
        SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
        FROM posts p 
        LEFT JOIN users u ON p.author_id = u.id 
        WHERE p.slug = ?
    '''
    return query_db(sql, (slug,), one=True)

def create_post(title, slug, content, published=False, author_id=None):
    # Boolean handling: Postgres expects True/False, SQLite 1/0. 
    # Python boolean maps correctly to both via adapters.
    sql = 'INSERT INTO posts (title, slug, content, published, author_id) VALUES (?, ?, ?, ?, ?)'
    return query_db(sql, (title, slug, content, published, author_id), commit=True)

def update_post(post_id, title, slug, content, published):
    sql = '''
        UPDATE posts 
        SET title = ?, slug = ?, content = ?, published = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    '''
    return query_db(sql, (title, slug, content, published, post_id), commit=True)

def delete_post(post_id):
    sql = 'DELETE FROM posts WHERE id = ?'
    return query_db(sql, (post_id,), commit=True)

# --- Submissions ---

def create_contact_submission(name, email, subject, message):
    sql = 'INSERT INTO contact_submissions (name, email, subject, message) VALUES (?, ?, ?, ?)'
    return query_db(sql, (name, email, subject, message), commit=True)

def get_all_contact_submissions():
    sql = 'SELECT * FROM contact_submissions ORDER BY created_at DESC'
    return query_db(sql)

def create_question_submission(name, email, title, description, expected_sql):
    sql = 'INSERT INTO question_submissions (name, email, title, description, expected_sql) VALUES (?, ?, ?, ?, ?)'
    return query_db(sql, (name, email, title, description, expected_sql), commit=True)

def get_all_question_submissions():
    sql = 'SELECT * FROM question_submissions ORDER BY created_at DESC'
    return query_db(sql)
