import sqlite3
from datetime import datetime
from pathlib import Path
from passlib.context import CryptContext

DB_FILE = "blogs.db"
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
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
    # Check if full_name column exists
    try:
        conn.execute('SELECT full_name FROM users LIMIT 1')
    except sqlite3.OperationalError:
         # Add columns if missing
        try:
             conn.execute('ALTER TABLE users ADD COLUMN full_name TEXT')
             conn.execute('ALTER TABLE users ADD COLUMN job_title TEXT')
             conn.execute('ALTER TABLE users ADD COLUMN linkedin_url TEXT')
             conn.execute('ALTER TABLE users ADD COLUMN website_url TEXT')
        except sqlite3.OperationalError:
             pass

    # Create Posts Table (with author_id if new)
    # Check if author_id exists in posts table, if not, migrate
    try:
        conn.execute('SELECT author_id FROM posts LIMIT 1')
    except sqlite3.OperationalError:
        # Table exists but column might not, or table doesn't exist.
        # Let's create table if not exists first.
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
        
        # If table existed but no author_id, add it
        try:
             conn.execute('ALTER TABLE posts ADD COLUMN author_id INTEGER REFERENCES users(id)')
        except sqlite3.OperationalError:
             # Column likely exists or table was just created
             pass

    # Create Default Admin if no users
    user = conn.execute('SELECT * FROM users LIMIT 1').fetchone()
    if not user:
        hashed = pwd_context.hash("admin123")
        conn.execute('INSERT INTO users (username, password_hash, is_admin) VALUES (?, ?, ?)', 
                     ("admin", hashed, True))
        conn.commit()
    
    conn.commit()
    conn.close()

# --- User Operations ---

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_user(username, password, is_admin=False):
    conn = get_db_connection()
    try:
        hashed = get_password_hash(password)
        conn.execute('INSERT INTO users (username, password_hash, is_admin) VALUES (?, ?, ?)',
                     (username, hashed, is_admin))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    except Exception as e:
        print(f"Error creating user: {e}")
        return False
    finally:
        conn.close()

def update_user_profile(user_id, full_name, job_title, linkedin_url, website_url):
    conn = get_db_connection()
    try:
        conn.execute('''
            UPDATE users 
            SET full_name = ?, job_title = ?, linkedin_url = ?, website_url = ?
            WHERE id = ?
        ''', (full_name, job_title, linkedin_url, website_url, user_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error updating profile: {e}")
        return False
    finally:
        conn.close()

def get_user_by_username(username):
    conn = get_db_connection()
    try:
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        return user
    finally:
        conn.close()

def get_all_users():
    conn = get_db_connection()
    try:
        users = conn.execute('SELECT * FROM users ORDER BY created_at DESC').fetchall()
        return users
    finally:
        conn.close()

# --- Post Operations ---

def get_all_posts(published_only=True):
    conn = get_db_connection()
    try:
        if published_only:
            sql = '''
                SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
                FROM posts p 
                LEFT JOIN users u ON p.author_id = u.id 
                WHERE p.published = 1 
                ORDER BY p.created_at DESC
            '''
        else:
            sql = '''
                SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
                FROM posts p 
                LEFT JOIN users u ON p.author_id = u.id 
                ORDER BY p.created_at DESC
            '''
        posts = conn.execute(sql).fetchall()
        return posts
    finally:
        conn.close()

def get_post(post_id):
    conn = get_db_connection()
    try:
        post = conn.execute('''
            SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
            FROM posts p 
            LEFT JOIN users u ON p.author_id = u.id 
            WHERE p.id = ?
        ''', (post_id,)).fetchone()
        return post
    finally:
        conn.close()

def get_post_by_slug(slug):
    conn = get_db_connection()
    try:
        post = conn.execute('''
            SELECT p.*, u.username as author_name, u.full_name, u.job_title, u.linkedin_url, u.website_url 
            FROM posts p 
            LEFT JOIN users u ON p.author_id = u.id 
            WHERE p.slug = ?
        ''', (slug,)).fetchone()
        return post
    finally:
        conn.close()

def create_post(title, slug, content, published=False, author_id=None):
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO posts (title, slug, content, published, author_id) VALUES (?, ?, ?, ?, ?)',
                     (title, slug, content, published, author_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Duplicate slug
        return False
    except Exception as e:
        print(f"Error creating post: {e}")
        return False
    finally:
        conn.close()

def update_post(post_id, title, slug, content, published):
    conn = get_db_connection()
    try:
        conn.execute('''
            UPDATE posts 
            SET title = ?, slug = ?, content = ?, published = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, slug, content, published, post_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Duplicate slug
        return False
    except Exception as e:
        print(f"Error updating post: {e}")
        return False
    finally:
        conn.close()

def delete_post(post_id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM posts WHERE id = ?', (post_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error deleting post: {e}")
        return False
    finally:
        conn.close()
