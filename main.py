from fastapi import FastAPI, Request, Form, Response, Cookie, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
import sqlite3
import psycopg2
import psycopg2.extras
from functools import lru_cache
from pathlib import Path
from questions import QUESTION_SETS, get_questions, get_question_set_info
import os
import re
import shutil
import uuid
import hashlib
from datetime import datetime
from pathlib import Path
from PIL import Image
import io
import random
from dotenv import load_dotenv
import blog_db
import questions_db
import sql75_loader
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import pyotp
import dns.resolver
import httpx

# Load environment variables from .env
load_dotenv()

USE_SUPABASE = os.getenv("USE_SUPABASE", "False").lower() == "true"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

SESSION_COOKIE_NAME = "session_token"
IS_PRODUCTION = os.getenv("VERCEL") == "1" or USE_SUPABASE

# In-memory store for rate limiting (email+content hash -> timestamp)
SUBMISSION_CACHE = {}

# Initialize Blog DB
try:
    blog_db.init_db()
except Exception as e:
    print(f"ERROR: Failed to initialize blog database: {e}")
    # We continue to allow the main app to start even if the blog is down

# Initialize Questions DB
try:
    questions_db.init_db()
except Exception as e:
    print(f"ERROR: Failed to initialize questions database: {e}")

from fastapi.middleware.gzip import GZipMiddleware

class CacheControlStaticFiles(StaticFiles):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        if isinstance(response, (FileResponse, Response)):
            ext = os.path.splitext(path)[1].lower()
            if ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".ico", ".woff", ".woff2", ".ttf"):
                max_age = 2592000  # 30 days for images and fonts
            elif ext in (".css", ".js"):
                max_age = 604800  # 7 days for CSS and JS
            else:
                max_age = 86400  # 1 day for everything else
            response.headers["Cache-Control"] = f"public, max-age={max_age}"
        return response

app = FastAPI()
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.mount("/static", CacheControlStaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def get_optional_user(request: Request):
    """Never raises. Returns the logged-in public user dict, or None.
    Separate from the admin `get_current_user` below - this is for the
    optional public signup/login system, not the admin panel."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        return None
    user_id = blog_db.verify_session_cookie(token)
    if user_id is None:
        return None
    return blog_db.get_user_by_id(user_id)


@app.middleware("http")
async def attach_optional_user(request: Request, call_next):
    """Makes request.state.user available in every template (Starlette
    auto-injects `request` into the Jinja context), with zero changes needed
    to any existing route. Costs nothing for anonymous requests (no cookie ->
    no DB call)."""
    request.state.user = None
    if not request.url.path.startswith("/static"):
        request.state.user = await run_in_threadpool(get_optional_user, request)
    return await call_next(request)


def set_session_cookie(response: Response, user_id: int):
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=blog_db.create_session_cookie(user_id),
        max_age=blog_db.SESSION_MAX_AGE_SECONDS,
        httponly=True,
        samesite="lax",
        secure=IS_PRODUCTION,
        path="/",
    )

# Ensure static/uploads exists
UPLOAD_DIR = Path("static/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse("static/favicon.png")

@app.get("/ads.txt", include_in_schema=False)
async def ads_txt():
    return FileResponse("static/ads.txt")

@app.get("/robots.txt", include_in_schema=False)
async def robots_txt():
    return FileResponse("static/robots.txt")

from datetime import datetime

def format_date(value):
    if not value:
        return ""
    if isinstance(value, datetime):
        return value.strftime('%Y-%m-%d')
    return str(value)[:10]

templates.env.globals.update({
    "now": datetime.now,
    "start_import": lambda x: None, # Dummy if needed
    "get_question_slug": sql75_loader.get_question_slug,
})
def sum_string_chars(s: str) -> int:
    """Sum the ASCII values of all characters in a string."""
    return sum(ord(c) for c in s)

templates.env.filters["sum_string_chars"] = sum_string_chars
templates.env.filters["format_date"] = format_date

async def send_email(subject: str, body: str, reply_to: str = None, to_email: str = None):
    """Helper to send email via SMTP. Defaults to ADMIN_EMAIL (contact/question
    form notifications); pass to_email to send to an arbitrary recipient (e.g.
    an OTP verification code)."""
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT")
    smtp_user = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    admin_email = os.getenv("ADMIN_EMAIL", "grvrao007@gmail.com")
    recipient = to_email or admin_email

    if not all([smtp_server, smtp_port, smtp_user, smtp_password]):
        print("WARNING: SMTP not configured. Email NOT sent.")
        print(f"To: {recipient}")
        print(f"Subject: {subject}")
        print(f"Body: {body}")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_user
        msg['To'] = recipient
        msg['Subject'] = subject
        if reply_to:
            msg['Reply-To'] = reply_to

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(smtp_server, int(smtp_port))
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"ERROR: Failed to send email: {e}")
        return False

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    print(f"Validation Error: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )


SCHEMAS_DIR = Path("schemas")

@lru_cache(maxsize=16)
def load_schema(file_name: str) -> str:
    # Cache schema text to avoid disk reads on every request
    return (SCHEMAS_DIR / file_name).read_text()

def get_postgres_connection():
    return psycopg2.connect(
        user=os.getenv("user"),
        password=os.getenv("password"),
        host=os.getenv("host"),
        port=os.getenv("port"),
        dbname=os.getenv("dbname")
    )

def execute_user_sql(schema_name: str, schema_sql: str, user_sql: str):
    """
    Run user SQL. 
    If schema_name is 'hospital.sql' AND USE_SUPABASE is True, runs against Supabase.
    Otherwise, runs against in-memory SQLite.
    """
    
    import re
    
    def strip_sql_comments(sql: str) -> str:
        """
        Strips SQL comments (both -- and /* */) while preserving string literals.
        """
        pattern = r"('(''|[^'])*')|(/\*[\s\S]*?\*/)|(--[^\r\n]*)"
        regex = re.compile(pattern)

        def _replacer(match):
            # Group 1: String literal - keep as is
            if match.group(1):
                return match.group(1)
            # Group 2/3: Comment - replace with space
            else:
                return " "
                
        return regex.sub(_replacer, sql)

    cleaned_sql = strip_sql_comments(user_sql).strip()
    
    # Check for empty query
    if not cleaned_sql:
        raise ValueError("Query is empty.")

    # 3. Restriction: Only allow SELECT or WITH (for CTEs)
    cleaned_lower = cleaned_sql.lower()
    if not (cleaned_lower.startswith("select") or cleaned_lower.startswith("with")):
        raise ValueError("Only SELECT queries are allowed.")

    if schema_name == "hospital.sql" and USE_SUPABASE:
        return execute_postgres_sql(cleaned_sql)
    else:
        return execute_sqlite_sql(schema_sql, cleaned_sql)

def deduplicate_column_names(columns):
    """
    Handle duplicate column names by appending _1, _2, etc. suffixes.
    Example: ['name', 'age', 'name', 'name'] -> ['name', 'age', 'name_1', 'name_2']
    """
    seen = {}
    result = []
    for col in columns:
        if col not in seen:
            seen[col] = 0
            result.append(col)
        else:
            seen[col] += 1
            result.append(f"{col}_{seen[col]}")
    return result

def execute_sqlite_sql(schema_sql: str, user_sql: str):
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(schema_sql)
        cursor = conn.execute(user_sql)
        rows = cursor.fetchall()
        original_columns = [d[0] for d in cursor.description] if cursor.description else []
        
        # Deduplicate column names to handle cases like "SELECT d1.id, d2.id"
        columns = deduplicate_column_names(original_columns)
        
        # Convert rows to dictionaries with deduplicated column names
        deduped_rows = []
        for row in rows:
            row_dict = {}
            for i, col_name in enumerate(columns):
                row_dict[col_name] = row[i]
            deduped_rows.append(row_dict)
        
        return deduped_rows, columns
    finally:
        conn.close()

def execute_postgres_sql(user_sql: str):
    conn = get_postgres_connection()
    try:
        with conn.cursor() as cursor:
            conn.autocommit = False 
            cursor.execute(user_sql)
            
            if cursor.description:
                original_columns = [desc[0] for desc in cursor.description]
                columns = deduplicate_column_names(original_columns)
                raw_rows = cursor.fetchall()
                
                # Convert to dictionaries with deduplicated column names
                rows = []
                for row in raw_rows:
                    row_dict = {}
                    for i, col_name in enumerate(columns):
                        row_dict[col_name] = row[i]
                    rows.append(row_dict)
            else:
                columns = []
                rows = []
                
            conn.rollback() # Always rollback to keep DB clean
            return rows, columns
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

@app.get("/Home", include_in_schema=False)
@app.get("/home", include_in_schema=False)
async def old_home_redirect():
    return RedirectResponse(url="/practice", status_code=status.HTTP_301_MOVED_PERMANENTLY)

def normalize_sql(sql: str) -> str:
    """Looser comparison: lowercase, strip trailing semicolons, collapse whitespace."""
    stripped = sql.replace(";", " ;")
    collapsed = " ".join(stripped.split())
    return collapsed.strip(" ;").lower()

@app.get("/practice", response_class=HTMLResponse)
async def home_page(request: Request):
    combined_sets = dict(QUESTION_SETS)
    combined_sets["sql75"] = sql75_loader.as_question_set()
    return templates.TemplateResponse(request, "home.html", {
        "request": request,
        "question_sets": combined_sets
    })

@app.get("/sql75", response_class=HTMLResponse)
async def sql75_page(request: Request):
    questions = sql75_loader.get_all_questions()
    return templates.TemplateResponse(request, "sql75.html", {
        "request": request,
        "questions": questions
    })

@app.get("/about", response_class=HTMLResponse)
async def about_page(request: Request):
    return templates.TemplateResponse(request, "about.html", {
        "request": request
    })

@app.get("/privacy", response_class=HTMLResponse)
async def privacy_page(request: Request):
    return templates.TemplateResponse(request, "privacy.html", {
        "request": request
    })

@app.get("/sql-query-formatter", response_class=HTMLResponse)
async def sql_formatter_page(request: Request):
    return templates.TemplateResponse(request, "sql_query_formatter.html", {
        "request": request
    })

@app.get("/sitemap.xml", response_class=HTMLResponse)
async def sitemap():
    base_url = "https://www.sqlpractice.in"
    urls = []
    
    # Static Pages
    static_pages = [
        "/",
        "/practice",
        "/sql75",
        "/sql-query-formatter",
        "/blog"
    ]
    
    for page in static_pages:
        urls.append(f"""
        <url>
            <loc>{base_url}{page}</loc>
            <changefreq>daily</changefreq>
            <priority>1.0</priority>
        </url>
        """)
    
    # Blog Posts
    posts = await run_in_threadpool(blog_db.get_all_posts)
    for post in posts:
        urls.append(f"""
        <url>
            <loc>{base_url}/blog/{post['slug']}</loc>
            <changefreq>weekly</changefreq>
            <priority>0.9</priority>
        </url>
        """)
    
    # Question Sets
    combined_sets = dict(QUESTION_SETS)
    combined_sets["sql75"] = sql75_loader.as_question_set()
    for set_id in combined_sets.keys():
        urls.append(f"""
        <url>
            <loc>{base_url}/?set={set_id}</loc>
            <changefreq>daily</changefreq>
            <priority>0.8</priority>
        </url>
        """)
        
    # Individual Questions
    # Build list of all questions including static, sql75, and db questions
    all_questions = []
    for q_set in combined_sets.values():
        for q in q_set["questions"]:
            all_questions.append(q)
    db_qs = questions_db.get_all_questions(active_only=True)
    for q in db_qs:
        if not any(x["id"] == q["id"] for x in all_questions):
            all_questions.append(q)
            
    for q in all_questions:
        q_slug = q.get("slug") or sql75_loader.get_question_slug(q.get("title", ""))
        urls.append(f"""
        <url>
            <loc>{base_url}/question/{q_slug}</loc>
            <changefreq>weekly</changefreq>
            <priority>0.7</priority>
        </url>
        """)
        
    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
        {"".join(urls)}
    </urlset>
    """
    return Response(content=xml_content, media_type="application/xml")

def group_questions_by_topic(questions):
    """Group questions by topic for display."""
    from collections import OrderedDict
    grouped = OrderedDict()
    for q in questions:
        topic = q.get("topic", "Other")
        if topic not in grouped:
            grouped[topic] = []
        grouped[topic].append(q)
    return grouped

def get_db_schema(schema_name: str, schema_sql: str):
    """Introspect schema. Uses Postgres introspection for hospital.sql if enabled, else SQLite."""
    if schema_name == "hospital.sql" and USE_SUPABASE:
        return get_postgres_schema()
    else:
        return get_sqlite_schema(schema_sql)

def get_sqlite_schema(schema_sql: str):
    conn = sqlite3.connect(":memory:")
    conn.executescript(schema_sql)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [row[0] for row in cursor.fetchall()]
    
    schema = {}
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table})")
        # row: cid, name, type, notnull, dflt_value, pk
        columns = [{"name": row[1], "type": row[2], "pk": row[5]} for row in cursor.fetchall()]
        schema[table] = columns
        
    conn.close()
    return schema

def get_postgres_schema():
    conn = get_postgres_connection()
    try:
        with conn.cursor() as cursor:
            # Get public tables
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            tables = [row[0] for row in cursor.fetchall()]
            
            schema = {}
            for table in tables:
                cursor.execute("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_name = %s
                    ORDER BY ordinal_position
                """, (table,))
                
                # Fetch PK info separately or simplify. Let's simplfy for now or try to fetch PKs.
                # Just basic columns first.
                columns = []
                rows = cursor.fetchall()
                
                # Get Primary Keys
                cursor.execute("""
                    SELECT kcu.column_name
                    FROM information_schema.table_constraints tc
                    JOIN information_schema.key_column_usage kcu
                      ON tc.constraint_name = kcu.constraint_name
                      AND tc.table_schema = kcu.table_schema
                    WHERE tc.constraint_type = 'PRIMARY KEY' 
                      AND tc.table_name = %s
                """, (table,))
                pks = {row[0] for row in cursor.fetchall()}

                for row in rows:
                    col_name = row[0]
                    col_type = row[1]
                    is_pk = col_name in pks
                    columns.append({"name": col_name, "type": col_type, "pk": is_pk})
                
                schema[table] = columns
        return schema
    except Exception as e:
        print(f"Error introspecting Postgres schema: {e}")
        return {}
    finally:
        conn.close()

@app.get("/schema_view")
def schema_view(request: Request, name: str = "hospital.sql"):
     try:
          sql = load_schema(name)
          db_schema = get_db_schema(name, sql)
          return templates.TemplateResponse(request, "schema_list.html", {
              "request": request,
              "db_schema": db_schema,
              "current_schema": name
          })
     except FileNotFoundError:
          return HTMLResponse(f"<div class='p-4 text-red-500'>Schema {name} not found</div>")

def get_available_schemas():
    """List available schema files."""
    return [f.name for f in SCHEMAS_DIR.glob("*.sql")]

TOPIC_DESCRIPTIONS = {
    # Practice & Super 70 Pack core topics
    "Basics & Filtering": "Practice core SQL querying with SELECT, WHERE, BETWEEN, IN, LIKE, NULL checks, ORDER BY, and DISTINCT on real tables.",
    "Aggregation Mastery": "Learn to summarize datasets using COUNT, SUM, AVG, MIN, MAX, GROUP BY, and HAVING to filter grouped results.",
    "Aggregation": "Summarize business and employee data using COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING, and UNION ALL subtotals.",
    "Inner Join Mastery": "Combine matching records across related tables using INNER JOIN on primary and foreign keys.",
    "Left Join": "Keep every row from the left table and detect unmatched records with LEFT JOIN and IS NULL filtering.",
    "Right Join (Simulated)": "Preserve all rows from the secondary table in SQLite by reversing table order with LEFT JOIN.",
    "Cross Join": "Generate Cartesian products with CROSS JOIN to explore every combination between two sets of rows.",
    "Self Join": "Join a table to itself using aliases to compare rows, build hierarchies, and find relationships within one dataset.",
    "Joins": "Master INNER JOIN, LEFT JOIN, FULL OUTER JOIN, and self-joins across employee and department tables.",
    "Subqueries & CTEs": "Break complex SQL problems into readable steps using nested subqueries, correlated queries, and WITH common table expressions.",
    "Window Functions": "Compute rankings, running totals, moving averages, quartiles, and row comparisons using OVER(), RANK(), ROW_NUMBER(), LAG(), LEAD(), and NTILE().",
    "Advanced & Tricky": "Tackle interview-style edge cases including gaps and islands, consecutive dates, deduplication, and multi-step transformations.",
    "Real-World Scenarios": "Apply joins, aggregation, and window logic to practical reporting and analytics problems from technical interviews.",
    # Super Hard 10 topics
    "Advanced Analytics": "Combine CTEs, window functions, and multi-table joins to solve complex analytical reporting questions.",
    "Age Demographics": "Segment populations by birth date and age groups to analyze distributions and trends.",
    "Collaboration Analysis": "Measure relationships and shared activity between doctors and patients using self-joins and grouped metrics.",
    "Cost Analysis": "Break down healthcare admission expenses using conditional aggregation, ratios, and comparisons.",
    "Cost Management": "Identify high-cost outliers and spending patterns across departments and diagnoses.",
    "Demographics": "Analyze patient populations across gender, province, and clinical attributes with multi-condition filtering.",
    "Efficiency Analysis": "Evaluate length of stay, cost per day, and relative efficiency using date math and ranking functions.",
    "Patient Journey": "Trace multi-visit patient histories chronologically using LAG(), LEAD(), and window framing.",
    "Readmission Analysis": "Detect repeat admissions within specific time windows using date differences and self-joins or window functions.",
    "Workload Analysis": "Measure attending doctor caseloads, admission volume, and scheduling balance over time.",
    # Data Analyst Toolkit topics
    "Business Intelligence": "Build executive-ready KPI queries covering revenue, margins, and operational reporting.",
    "Cohort Analysis": "Group customers or users by signup or first-order period to track behavior over time.",
    "Compensation Analytics": "Analyze salary bands, pay equity, and department compensation distributions.",
    "Customer Segmentation": "Classify customers into tiers such as new, repeat, and lapsed using conditional logic and aggregates.",
    "Growth Metrics": "Calculate month-over-month, quarter-over-quarter, and year-over-year percentage growth rates.",
    "Organizational Analytics": "Query manager-employee hierarchies, spans of control, and reporting depth with recursive CTEs.",
    "Performance Analysis": "Rank products, teams, and employees by key performance metrics using window functions.",
    "Retention & Churn": "Measure repeat purchasing, active retention, and customer churn intervals.",
    "Time Series Analysis": "Aggregate metrics across days, months, and quarters with moving averages and period comparisons.",
    "Workforce Analytics": "Track employee tenure buckets, headcount trends, and hiring activity over time.",
    # Master Inner Join difficulty tiers
    "Easy": "Start with straightforward two-table INNER JOIN queries to match records on primary and foreign keys.",
    "Medium": "Practice multi-table INNER JOIN queries combined with WHERE filters, GROUP BY, and sorting.",
    "Hard": "Solve complex multi-table INNER JOIN scenarios with aggregations, HAVING filters, and analytical logic.",
}

@app.get("/", response_class=HTMLResponse)
async def editor(request: Request, set: str = "practice"):
    if set == "sql75":
        questions = sql75_loader.get_all_questions()
        set_info = sql75_loader.get_set_info()
    else:
        questions = get_questions(set)
        set_info = get_question_set_info(set)
    grouped_questions = group_questions_by_topic(questions)
    
    # Get schema for the first question (assuming valid for the set)
    # Default to hospital.sql if not found
    default_schema = "hospital.sql"
    if questions:
         default_schema = questions[0].get("schema_file", "hospital.sql")
    
    schema_sql = load_schema(default_schema)
    db_schema = get_db_schema(default_schema, schema_sql)
    available_schemas = get_available_schemas()

    # Combined sets dictionary
    combined_sets = dict(QUESTION_SETS)
    combined_sets["sql75"] = sql75_loader.as_question_set()

    return templates.TemplateResponse(request, "index.html", {
        "request": request,
        "questions": questions,
        "grouped_questions": grouped_questions,
        "topic_descriptions": TOPIC_DESCRIPTIONS,
        "default_question": questions[0] if questions else None,
        "current_set": set_info,
        "db_schema": db_schema,
        "current_schema": default_schema,
        "available_schemas": available_schemas,
        "question_sets": combined_sets
    })

def resolve_question_by_id_or_slug(identifier: str) -> tuple[dict, str]:
    """
    Given a string identifier (which could be an integer ID like '1001', a string ID like 'q001',
    or a slug like 'patient-admission-report'), find and return the question dict and target_set_id.
    Returns (None, None) if not found.
    """
    # 1. Try numeric parsing
    try:
        qid = int(identifier)
    except ValueError:
        qid = None

    if qid is not None:
        # Special case for Playground mode
        if qid == -1:
            return None, None
        q = questions_db.get_question(qid)
        if q:
            return q, None
        q = sql75_loader.get_question(qid)
        if q:
            return q, "sql75"
        for set_id, q_set in QUESTION_SETS.items():
            for q in q_set["questions"]:
                if q["id"] == qid:
                    return q, set_id

    # 2. Try slugified or string-id match
    for q in sql75_loader.get_all_questions():
        if q.get("question_id") == identifier or q.get("slug") == identifier:
            return q, "sql75"
            
    for q in questions_db.get_all_questions(active_only=True):
        q_slug = q.get("slug") or sql75_loader.get_question_slug(q.get("title", ""))
        if q.get("question_id") == identifier or q_slug == identifier:
            return q, None

    for set_id, q_set in QUESTION_SETS.items():
        for q in q_set["questions"]:
            q_slug = q.get("slug") or sql75_loader.get_question_slug(q.get("title", ""))
            if q.get("question_id") == identifier or q_slug == identifier:
                return q, set_id

    return None, None

@app.get("/question/random", response_class=RedirectResponse)
async def random_question_redirect():
    questions = sql75_loader.get_all_questions()
    if not questions:
        raise HTTPException(status_code=404, detail="No SQL 75 questions found")
    random_q = random.choice(questions)
    slug = random_q.get("slug") or sql75_loader.get_question_slug(random_q.get("title", ""))
    return RedirectResponse(url=f"/question/{slug}", status_code=303)

@app.get("/question/{question_id_or_slug}", response_class=HTMLResponse)
async def single_question_view(request: Request, question_id_or_slug: str):
    target_question, target_set_id = resolve_question_by_id_or_slug(question_id_or_slug)

    if not target_question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Define the sequence of questions to use for pagination
    if target_set_id == "sql75":
        set_questions = sql75_loader.get_all_questions()
    elif target_set_id:
        set_questions = QUESTION_SETS[target_set_id]["questions"]
    else:
        # DB questions or fallback: build list of all active questions
        set_questions = []
        for q_set in QUESTION_SETS.values():
            set_questions.extend(q_set["questions"])
        for q in sql75_loader.get_all_questions():
            if not any(x["id"] == q["id"] for x in set_questions):
                set_questions.append(q)
        for q in questions_db.get_all_questions(active_only=True):
            if not any(x["id"] == q["id"] for x in set_questions):
                set_questions.append(q)

    # Compute prev/next within the determined set sequence
    try:
        idx = next(i for i, q in enumerate(set_questions) if q["id"] == target_question["id"])
    except StopIteration:
        idx = -1

    prev_slug = None
    next_slug = None
    if idx > 0:
        prev_q = set_questions[idx - 1]
        prev_slug = prev_q.get("slug") or sql75_loader.get_question_slug(prev_q.get("title", ""))
    if idx >= 0 and idx < len(set_questions) - 1:
        next_q = set_questions[idx + 1]
        next_slug = next_q.get("slug") or sql75_loader.get_question_slug(next_q.get("title", ""))

    if target_set_id == "sql75":
        set_info = sql75_loader.get_set_info()
    elif target_set_id:
        set_info = get_question_set_info(target_set_id)
    else:
        set_info = {"title": "SQL Practice", "icon": "fa-database", "schema_locked": False}

    schema_name = target_question.get("schema_file", "hospital.sql")
    try:
        schema_sql = load_schema(schema_name)
        db_schema = get_db_schema(schema_name, schema_sql)
    except FileNotFoundError:
        schema_sql = ""
        db_schema = {}

    available_schemas = get_available_schemas()
    question_slug = target_question.get("slug") or sql75_loader.get_question_slug(target_question.get("title", ""))

    return templates.TemplateResponse(request, "single_question.html", {
        "request": request,
        "question": target_question,
        "current_set": set_info,
        "db_schema": db_schema,
        "current_schema": schema_name,
        "available_schemas": available_schemas,
        "prev_slug": prev_slug,
        "next_slug": next_slug,
        "total_questions": len(set_questions),
        "current_index": idx + 1,
        "question_slug": question_slug,
        "set_id": target_set_id or "custom",
    })

@app.post("/run")
async def run_sql(request: Request, question_id: str = Form(), user_sql: str = Form(default=""), schema_name: str = Form(default=None)):
    # Special Case: Playground Mode (ID = -1)
    if question_id == "-1":
        target_schema_file = schema_name if schema_name else "hospital.sql"
        try:
            schema_sql = load_schema(target_schema_file)
            user_rows, user_columns = await run_in_threadpool(execute_user_sql, target_schema_file, schema_sql, user_sql)
            return {
                "result": {
                    "success": True,
                    "rows": [dict(row) for row in user_rows],
                    "columns": user_columns,
                },
                "correct": None, # Indicates Playground/No Validation
                "expected": None,
            }
        except Exception as e:
             return {
                "result": {"success": False, "error": str(e)},
                "correct": False,
                "expected": None,
            }

    # Standard Question Logic — check static sets, then SQL75 JSON, then DB
    question, target_set_id = resolve_question_by_id_or_slug(question_id)

    if not question:
        return {"result": {"success": False, "error": "Question not found"}, "correct": False}
    
    # Use override schema if provided, else question default
    target_schema_file = schema_name if schema_name else question["schema_file"]
    
    try:
        schema_sql = load_schema(target_schema_file)
    except Exception:
        # Fallback if schema override is invalid
        target_schema_file = question["schema_file"]
        schema_sql = load_schema(target_schema_file)

    try:
        user_rows, user_columns = await run_in_threadpool(execute_user_sql, target_schema_file, schema_sql, user_sql)
        result = {
            "success": True,
            "rows": [dict(row) for row in user_rows],
            "columns": user_columns,
        }
    except Exception as e:
        return {
            "result": {"success": False, "error": str(e)},
            "correct": False,
            "expected": question["expected_sql"],
        }

    try:
        # Use ORIGINAL schema for expected result correctness check? 
        # Actually correctnes check assumes the QUESTION's schema. 
        # If user switches schema, they might just be playing around.
        # But let's run expected SQL against the original schema to avoid errors if tables mismatch.
        
        # NOTE: If target is postgres, expected query should also run against postgres to match data.
        # Since 'question["schema_file"]' is usually 'hospital.sql', this will also run on Postgres if it matches.
        
        ex_schema_file = question["schema_file"]
        original_schema_sql = load_schema(ex_schema_file)
        expected_rows, expected_columns = await run_in_threadpool(execute_user_sql, ex_schema_file, original_schema_sql, question["expected_sql"])
        
        def _normalize_rows(rows):
            normalized = []
            for row in rows:
                values = row.values() if isinstance(row, dict) else row
                normalized.append(tuple(v.casefold() if isinstance(v, str) else v for v in values))
            return normalized

        user_set = _normalize_rows(user_rows)
        expected_set = _normalize_rows(expected_rows)

        # Compare values only, not column aliases. Question prompts don't dictate what
        # to name computed/aggregate columns, so a user's own alias choice (e.g.
        # "maximum_weight" instead of "max_weight") shouldn't fail an otherwise-correct
        # query. Row order still matters (no sorting) since some questions require it.
        # String values are compared case-insensitively because label capitalization
        # (e.g. 'Normal' vs 'normal') is presentation, not SQL logic.
        correct = (user_set == expected_set) and (len(user_columns) == len(expected_columns))
    except Exception as e:
        print(f"Expected SQL failed: {e}")
        correct = False

    current_user = request.state.user
    if current_user:
        # Record every graded attempt (right or wrong) so the dashboard can show
        # both "attempted" and "solved" counts. Never lets a tracking failure
        # break grading for the user.
        slug = question.get("slug") or sql75_loader.get_question_slug(question.get("title", ""))
        try:
            await run_in_threadpool(
                blog_db.record_progress,
                current_user["id"],
                slug,
                question.get("title", ""),
                question.get("topic"),
                question.get("difficulty"),
                correct,
                target_set_id,
            )
        except Exception as e:
            print(f"Failed to record progress: {e}")

    return {
        "result": result,
        "correct": correct,
        "expected": question["expected_sql"],
    }

# --- Blog & Admin Routes ---

def get_current_user(request: Request):
    """Cookie-based auth dependency that returns the user object."""
    username = request.cookies.get("admin_user")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    user = blog_db.get_user_by_username(username)
    if not user:
        # Invalid cookie or user deleted
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
        
    return user

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if exc.status_code == status.HTTP_401_UNAUTHORIZED:
         # If unauthorized for admin routes, redirect to login
         if request.url.path.startswith("/admin"):
             return RedirectResponse(url="/admin/login", status_code=status.HTTP_303_SEE_OTHER)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


# --- Public User Accounts (optional signup/login, never required) ---

def _safe_next(next: str) -> str:
    """Only allow redirecting within the app - never to an absolute/external/protocol-relative URL."""
    if next and next.startswith("/") and not next.startswith("//"):
        return next
    return "/dashboard"

# --- Email OTP verification (pyotp: time-based codes, no OTP table/expiry bookkeeping needed) ---
OTP_INTERVAL_SECONDS = 300  # each code is valid ~5-10 min (with valid_window=1 below)

async def _send_otp_email(email: str, otp_secret: str, purpose: str = "verify") -> bool:
    code = pyotp.TOTP(otp_secret, interval=OTP_INTERVAL_SECONDS).now()
    if purpose == "reset":
        subject = "Your SQL Practice password reset code"
        body = f"Your password reset code is: {code}\n\nThis code expires in about 10 minutes.\nIf you didn't request this, you can ignore this email - your password won't change."
    else:
        subject = "Your SQL Practice verification code"
        body = f"Your verification code is: {code}\n\nThis code expires in about 10 minutes.\nIf you didn't request this, you can ignore this email."
    return await send_email(subject, body, to_email=email)

async def _validate_email_deliverable(email: str) -> tuple[bool, str]:
    """Best-effort check that an email can actually receive mail.
    Fails open (allows signup) on any lookup error, timeout, or missing API
    key - our own infrastructure hiccups should never block a real user."""
    domain = email.rsplit("@", 1)[-1]

    def _has_mx() -> bool:
        try:
            return len(dns.resolver.resolve(domain, "MX")) > 0
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers):
            return False
        except Exception:
            return True  # DNS hiccup - don't block signup on our own infra issues

    if not await run_in_threadpool(_has_mx):
        return False, "This email's domain doesn't appear to accept mail. Please check for typos."

    api_key = os.getenv("ABSTRACT_EMAIL_API_KEY")
    if not api_key:
        return True, ""  # no API key configured - MX check is all we can do

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                "https://emailvalidation.abstractapi.com/v1/",
                params={"api_key": api_key, "email": email},
            )
            data = resp.json()
        if data.get("deliverability") == "UNDELIVERABLE":
            return False, "This email address doesn't appear to exist. Please double-check it."
    except Exception:
        pass  # verification API hiccup/timeout - fail open, don't block signup

    return True, ""

def _mask_email(email: str) -> str:
    try:
        local, domain = email.split("@", 1)
        visible = local[:2]
        return f"{visible}{'*' * max(len(local) - 2, 1)}@{domain}"
    except ValueError:
        return email

@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    if request.state.user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request, "signup.html", {"request": request})

@app.post("/signup", response_class=HTMLResponse)
async def signup_submit(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
):
    username = username.strip()
    email = email.strip().lower()
    if not re.match(r'^[A-Za-z0-9_.-]{3,50}$', username):
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": "Username must be 3-50 characters (letters, numbers, _ . -)."})
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": "Please enter a valid email address."})
    deliverable, reason = await _validate_email_deliverable(email)
    if not deliverable:
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": reason})
    if len(password) < 8:
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": "Password must be at least 8 characters."})
    if password != confirm_password:
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": "Passwords do not match."})
    if blog_db.get_user_by_username(username):
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": "That username is already taken."})
    if blog_db.get_user_by_email(email):
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": "An account with that email already exists."})

    otp_secret = pyotp.random_base32()
    success = blog_db.create_user_pending_verification(username, email, password, otp_secret)
    if not success:
        return templates.TemplateResponse(request, "signup.html",
            {"request": request, "error": "That username or email is already taken, or something went wrong."})

    user = blog_db.get_user_by_username(username)
    await _send_otp_email(email, otp_secret)
    return RedirectResponse(url=f"/verify-email?u={user['id']}", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/verify-email", response_class=HTMLResponse)
async def verify_email_page(request: Request, u: int):
    if request.state.user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    user = blog_db.get_user_by_id(u)
    if not user or user["email_verified"]:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request, "verify_email.html",
        {"request": request, "user_id": u, "masked_email": _mask_email(user["email"])})

@app.post("/verify-email", response_class=HTMLResponse)
async def verify_email_submit(request: Request, user_id: int = Form(...), code: str = Form(...)):
    user = blog_db.get_user_by_id(user_id)
    if not user or user["email_verified"]:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    totp = pyotp.TOTP(user["otp_secret"], interval=OTP_INTERVAL_SECONDS)
    if not totp.verify(code.strip(), valid_window=1):
        return templates.TemplateResponse(request, "verify_email.html",
            {"request": request, "user_id": user_id, "masked_email": _mask_email(user["email"]),
             "error": "That code is incorrect or has expired. Request a new one below."})

    blog_db.mark_email_verified(user_id)
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    set_session_cookie(response, user_id)
    return response

@app.post("/verify-email/resend", response_class=HTMLResponse)
async def verify_email_resend(request: Request, user_id: int = Form(...)):
    user = blog_db.get_user_by_id(user_id)
    if not user or user["email_verified"]:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    otp_secret = pyotp.random_base32()
    blog_db.set_otp_secret(user_id, otp_secret)
    sent = await _send_otp_email(user["email"], otp_secret)
    context = {"request": request, "user_id": user_id, "masked_email": _mask_email(user["email"])}
    if sent:
        context["success"] = "A new code has been sent."
    else:
        context["error"] = "Couldn't send an email right now - please try again shortly."
    return templates.TemplateResponse(request, "verify_email.html", context)


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, next: str = "/dashboard"):
    if request.state.user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request, "login.html", {"request": request, "next": next})

@app.post("/login", response_class=HTMLResponse)
async def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    next: str = Form(default="/dashboard"),
):
    user = blog_db.get_user_by_username(username.strip())
    if not user or not blog_db.verify_password(password, user["password_hash"]):
        return templates.TemplateResponse(request, "login.html",
            {"request": request, "error": "Invalid username or password.", "next": next})

    if not user["email_verified"]:
        # Account was created but never finished OTP verification - pick that back up
        # instead of silently refusing to log in.
        otp_secret = pyotp.random_base32()
        blog_db.set_otp_secret(user["id"], otp_secret)
        await _send_otp_email(user["email"], otp_secret)
        return RedirectResponse(url=f"/verify-email?u={user['id']}", status_code=status.HTTP_303_SEE_OTHER)

    response = RedirectResponse(url=_safe_next(next), status_code=status.HTTP_303_SEE_OTHER)
    set_session_cookie(response, user["id"])
    return response


@app.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    if request.state.user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request, "forgot_password.html", {"request": request})

@app.post("/forgot-password", response_class=HTMLResponse)
async def forgot_password_submit(request: Request, identifier: str = Form(...)):
    identifier = identifier.strip()
    user = blog_db.get_user_by_username(identifier) or blog_db.get_user_by_email(identifier.lower())
    if not user or not user["email"]:
        return templates.TemplateResponse(request, "forgot_password.html",
            {"request": request, "error": "No account found with that username or email."})

    otp_secret = pyotp.random_base32()
    blog_db.set_otp_secret(user["id"], otp_secret)
    await _send_otp_email(user["email"], otp_secret, purpose="reset")
    return RedirectResponse(url=f"/reset-password?u={user['id']}", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/reset-password", response_class=HTMLResponse)
async def reset_password_page(request: Request, u: int):
    user = blog_db.get_user_by_id(u)
    if not user or not user["otp_secret"]:
        return RedirectResponse(url="/forgot-password", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request, "reset_password.html",
        {"request": request, "user_id": u, "masked_email": _mask_email(user["email"] or "")})

@app.post("/reset-password", response_class=HTMLResponse)
async def reset_password_submit(
    request: Request,
    user_id: int = Form(...),
    code: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
):
    user = blog_db.get_user_by_id(user_id)
    if not user or not user["otp_secret"]:
        return RedirectResponse(url="/forgot-password", status_code=status.HTTP_303_SEE_OTHER)
    masked_email = _mask_email(user["email"] or "")

    if len(password) < 8:
        return templates.TemplateResponse(request, "reset_password.html",
            {"request": request, "user_id": user_id, "masked_email": masked_email,
             "error": "Password must be at least 8 characters."})
    if password != confirm_password:
        return templates.TemplateResponse(request, "reset_password.html",
            {"request": request, "user_id": user_id, "masked_email": masked_email,
             "error": "Passwords do not match."})

    totp = pyotp.TOTP(user["otp_secret"], interval=OTP_INTERVAL_SECONDS)
    if not totp.verify(code.strip(), valid_window=1):
        return templates.TemplateResponse(request, "reset_password.html",
            {"request": request, "user_id": user_id, "masked_email": masked_email,
             "error": "That code is incorrect or has expired. Request a new one below."})

    blog_db.reset_password(user_id, password)
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    set_session_cookie(response, user_id)
    return response

@app.post("/reset-password/resend", response_class=HTMLResponse)
async def reset_password_resend(request: Request, user_id: int = Form(...)):
    user = blog_db.get_user_by_id(user_id)
    if not user or not user["email"]:
        return RedirectResponse(url="/forgot-password", status_code=status.HTTP_303_SEE_OTHER)

    otp_secret = pyotp.random_base32()
    blog_db.set_otp_secret(user_id, otp_secret)
    sent = await _send_otp_email(user["email"], otp_secret, purpose="reset")
    context = {"request": request, "user_id": user_id, "masked_email": _mask_email(user["email"])}
    if sent:
        context["success"] = "A new code has been sent."
    else:
        context["error"] = "Couldn't send an email right now - please try again shortly."
    return templates.TemplateResponse(request, "reset_password.html", context)


@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return response


QUESTION_SET_DISPLAY = {
    "practice":             {"title": "SQL Practice",         "url": "/"},
    "super-hard-10":        {"title": "Super Hard 10",         "url": "/?set=super-hard-10"},
    "super-70-pack":        {"title": "Super 70 Pack",         "url": "/?set=super-70-pack"},
    "data-analyst-toolkit": {"title": "Data Analyst Toolkit",  "url": "/?set=data-analyst-toolkit"},
    "master-inner-join":    {"title": "Master Inner Join",     "url": "/?set=master-inner-join"},
    "sql75":                {"title": "SQL 75",                "url": "/sql75"},
}

def _get_set_totals():
    totals = {set_id: len(q_set["questions"]) for set_id, q_set in QUESTION_SETS.items()}
    totals["sql75"] = len(sql75_loader.get_all_questions())
    return totals

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    user = request.state.user
    if not user:
        return RedirectResponse(url="/login?next=/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    stats = await run_in_threadpool(blog_db.get_user_stats, user["id"])
    attempts = await run_in_threadpool(blog_db.get_user_progress, user["id"])
    continue_question = await run_in_threadpool(blog_db.get_next_unsolved, user["id"])
    set_progress_raw = await run_in_threadpool(blog_db.get_set_progress, user["id"])

    totals = _get_set_totals()
    set_progress = []
    for set_id, display in QUESTION_SET_DISPLAY.items():
        total = totals.get(set_id, 0)
        if not total:
            continue
        solved = set_progress_raw.get(set_id, {}).get("solved", 0)
        set_progress.append({
            "title": display["title"], "url": display["url"],
            "solved": solved, "total": total,
            "pct": round((solved / total) * 100) if total else 0,
        })

    return templates.TemplateResponse(request, "dashboard.html", {
        "request": request, "user": user, "stats": stats, "attempts": attempts,
        "continue_question": continue_question, "set_progress": set_progress,
    })



@app.get("/admin", include_in_schema=False)
async def admin_redirect():
    return RedirectResponse(url="/admin/login")

@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    return templates.TemplateResponse(request, "admin/login.html", {"request": request})

@app.post("/admin/login", response_class=HTMLResponse)
async def admin_login(request: Request, username: str = Form(...), password: str = Form(...)):
    user = blog_db.get_user_by_username(username)
    if not user or not blog_db.verify_password(password, user['password_hash']):
        return templates.TemplateResponse(request, "admin/login.html", {"request": request, "error": "Invalid username or password"})
    
    response = RedirectResponse(url="/admin/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    # Simple insecurity: Storing username in cookie. In prod, use signed sessions or JWT.
    # For this task, it's acceptable as per plan.
    response.set_cookie(key="admin_user", value=username, httponly=True)
    return response

@app.get("/admin/logout")
async def admin_logout():
    response = RedirectResponse(url="/admin/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("admin_user")
    response.delete_cookie("admin_user")
    return response

# ─── Admin: Question Manager ────────────────────────────────────────────────

@app.get("/admin/questions", response_class=HTMLResponse)
async def admin_questions_list(request: Request):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    questions = questions_db.get_all_questions(active_only=False)
    available_schemas = get_available_schemas()
    return templates.TemplateResponse(request, "admin/questions.html", {
        "request": request,
        "user": user,
        "questions": questions,
        "available_schemas": available_schemas,
    })

@app.get("/admin/questions/new", response_class=HTMLResponse)
async def admin_question_new(request: Request):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    available_schemas = get_available_schemas()
    return templates.TemplateResponse(request, "admin/edit_question.html", {
        "request": request,
        "user": user,
        "question": None,
        "available_schemas": available_schemas,
    })

@app.post("/admin/questions/new")
async def admin_question_create(
    request: Request,
    title: str = Form(...),
    difficulty: str = Form(...),
    topic: str = Form(...),
    company: str = Form(""),
    description: str = Form(...),
    schema_file: str = Form(...),
    starter_sql: str = Form(""),
    expected_sql: str = Form(...),
    is_active: bool = Form(False),
):
    try:
        get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    new_id = questions_db.create_question(
        title, difficulty, topic, company, description,
        schema_file, starter_sql, expected_sql, is_active
    )
    return RedirectResponse(url=f"/admin/questions?created={new_id}", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/admin/questions/{qid}/edit", response_class=HTMLResponse)
async def admin_question_edit(request: Request, qid: int):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    question = questions_db.get_question(qid)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    available_schemas = get_available_schemas()
    return templates.TemplateResponse(request, "admin/edit_question.html", {
        "request": request,
        "user": user,
        "question": question,
        "available_schemas": available_schemas,
    })

@app.post("/admin/questions/{qid}/edit")
async def admin_question_update(
    request: Request,
    qid: int,
    title: str = Form(...),
    difficulty: str = Form(...),
    topic: str = Form(...),
    company: str = Form(""),
    description: str = Form(...),
    schema_file: str = Form(...),
    starter_sql: str = Form(""),
    expected_sql: str = Form(...),
    is_active: bool = Form(False),
):
    try:
        get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    questions_db.update_question(
        qid, title, difficulty, topic, company, description,
        schema_file, starter_sql, expected_sql, is_active
    )
    return RedirectResponse(url=f"/admin/questions?updated={qid}", status_code=status.HTTP_303_SEE_OTHER)

@app.post("/admin/questions/{qid}/delete")
async def admin_question_delete(request: Request, qid: int):
    try:
        get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    questions_db.delete_question(qid)
    return RedirectResponse(url="/admin/questions?deleted=1", status_code=status.HTTP_303_SEE_OTHER)

@app.post("/admin/questions/{qid}/toggle")
async def admin_question_toggle(request: Request, qid: int):
    try:
        get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    questions_db.toggle_active(qid)
    return RedirectResponse(url="/admin/questions", status_code=status.HTTP_303_SEE_OTHER)

# ─── SQL75 JSON Question Management ──────────────────────────────────────────

@app.post("/admin/sql75/reload")
async def admin_sql75_reload(request: Request):
    """Invalidate the SQL75 JSON cache so next request re-reads the file.
    Safe to call after editing data/sql75_questions.json at runtime."""
    try:
        get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    sql75_loader.invalidate_cache()
    count = len(sql75_loader.get_all_questions())
    return JSONResponse({"ok": True, "message": f"SQL75 cache cleared. {count} questions reloaded."})

@app.get("/admin/sql75/questions", response_class=JSONResponse)
async def admin_sql75_list(request: Request):
    """List all SQL75 questions (JSON) — useful for admin tooling."""
    try:
        get_current_user(request)
    except HTTPException:
        raise HTTPException(status_code=401, detail="Not authenticated")
    questions = sql75_loader.get_all_questions()
    return JSONResponse({"total": len(questions), "questions": [
        {"id": q["id"], "question_id": q["question_id"], "title": q["title"],
         "difficulty": q["difficulty"], "topic": q["topic"]}
        for q in questions
    ]})



@app.get("/admin/profile", response_class=HTMLResponse)
async def admin_profile(request: Request):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
        
    return templates.TemplateResponse(request, "admin/profile.html", {"request": request, "user": user})

@app.post("/admin/profile")
async def update_profile(
    request: Request, 
    full_name: str = Form(""), 
    job_title: str = Form(""), 
    linkedin_url: str = Form(""), 
    website_url: str = Form("")
):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
        
    success = blog_db.update_user_profile(user['id'], full_name, job_title, linkedin_url, website_url)
    
    # Reload user to get updated fields
    updated_user = blog_db.get_user_by_username(user['username'])
    
    return templates.TemplateResponse(request, "admin/profile.html", {
        "request": request, 
        "user": updated_user, 
        "success": "Profile updated successfully" if success else None,
        "error": "Failed to update profile" if not success else None
    })

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
        
    posts = blog_db.get_all_posts(published_only=False)
    return templates.TemplateResponse(request, "admin/dashboard.html", {"request": request, "posts": posts, "user": user})

@app.get("/admin/users", response_class=HTMLResponse)
async def admin_users(request: Request):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    
    users = blog_db.get_all_users()
    return templates.TemplateResponse(request, "admin/users.html", {
        "request": request, 
        "users": users, 
        "current_user": user,
        "is_admin": user['is_admin']
    })

@app.post("/admin/users/new")
async def create_new_user(request: Request, username: str = Form(...), password: str = Form(...), is_admin: bool = Form(False)):
    try:
        current_user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    
    # Only admins can create users? Let's say yes.
    if not current_user['is_admin']:
         return HTMLResponse("Unauthorized", status_code=403)

    success = blog_db.create_user(username, password, is_admin)
    if success:
        return RedirectResponse(url="/admin/users", status_code=status.HTTP_303_SEE_OTHER)
    else:
        # Error (likely duplicate)
        users = blog_db.get_all_users()
        return templates.TemplateResponse(request, "admin/users.html", {
            "request": request, 
            "users": users, 
            "current_user": current_user, 
            "is_admin": current_user['is_admin'],
            "error": "Username already exists"
        })

@app.get("/admin/post/new", response_class=HTMLResponse)
async def new_post_page(request: Request):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    return templates.TemplateResponse(request, "admin/edit_post.html", {"request": request, "post": None, "user": user})

@app.post("/admin/post/new")
async def create_post(request: Request, title: str = Form(...), slug: str = Form(...), content: str = Form(...), published: bool = Form(False)):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    
    success = blog_db.create_post(title, slug, content, published, author_id=user['id'])
    if success:
        return RedirectResponse(url="/admin/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    else:
        return templates.TemplateResponse(request, "admin/edit_post.html", {
            "request": request, 
            "post": {"title": title, "slug": slug, "content": content, "published": published},
            "user": user,
            "error": "Error creating post. Slug might be duplicate."
        })

@app.get("/admin/post/{post_id}/edit", response_class=HTMLResponse)
async def edit_post_page(request: Request, post_id: int):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
    
    post = blog_db.get_post(post_id)
    if not post:
        return HTMLResponse("Post not found", status_code=404)
        
    return templates.TemplateResponse(request, "admin/edit_post.html", {"request": request, "post": post, "user": user})

@app.post("/admin/post/{post_id}/edit")
async def update_post(request: Request, post_id: int, title: str = Form(...), slug: str = Form(...), content: str = Form(...), published: bool = Form(False)):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")

    success = blog_db.update_post(post_id, title, slug, content, published)
    if success:
        return RedirectResponse(url="/admin/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    else:
        return templates.TemplateResponse(request, "admin/edit_post.html", {
            "request": request, 
            "post": {"id": post_id, "title": title, "slug": slug, "content": content, "published": published},
            "user": user,
            "error": "Error updating post."
        })

@app.post("/admin/post/{post_id}/delete")
async def delete_post(request: Request, post_id: int):
    try:
        # Actually lets use get_current_user logic
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
        
    success = blog_db.delete_post(post_id)
    # If success is False, error is logged in blog_db.
    # For now we still redirect to dashboard.
    return RedirectResponse(url="/admin/dashboard", status_code=status.HTTP_303_SEE_OTHER)

@app.post("/admin/upload/image")
async def upload_image(request: Request, file: UploadFile = File(...)):
    try:
        user = get_current_user(request)
    except HTTPException:
        return JSONResponse(status_code=403, content={"location": ""})

    # Validate image (basic extension check)
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")

    # Check file size (Read into memory first to check size and process)
    # 5MB limit = 5 * 1024 * 1024 bytes
    MAX_FILE_SIZE = 5 * 1024 * 1024
    
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 5MB.")

    # Generate unique filename
    # We will convert everything to jpg or png for consistency or just keep original ext?
    # Let's keep original extension but maybe normalize to lowercase
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ['.jpg', '.jpeg', '.png', '.webp', '.gif']:
         # Default to jpg if weird extension
         file_ext = '.jpg'
         
    filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOAD_DIR / filename
    
    # Process Image with Pillow
    try:
        image = Image.open(io.BytesIO(contents))
        
        # Resize if too large (max 1200px width/height)
        max_dimension = 1200
        if image.width > max_dimension or image.height > max_dimension:
            image.thumbnail((max_dimension, max_dimension))
            
        # For JPEG/WEBP, we can specify quality
        # Convert RGBA to RGB if saving as JPEG
        if file_ext in ['.jpg', '.jpeg']:
            if image.mode in ("RGBA", "P"):
                image = image.convert("RGB")
            image.save(file_path, quality=85, optimize=True)
        elif file_ext == '.webp':
            image.save(file_path, quality=85, optimize=True)
        elif file_ext == '.png':
            image.save(file_path, optimize=True)
        else:
             # GIF or others, just save
             image.save(file_path)
             
    except Exception as e:
        print(f"Image processing failed: {e}")
        # Fallback to raw write if PIL fails (unlikely for valid images)
        with open(file_path, "wb") as buffer:
            buffer.write(contents)
        
    return {"location": f"/static/uploads/{filename}"}

# --- Public Blog Routes ---

@app.get("/blog", response_class=HTMLResponse)
async def blog_list(request: Request):
    posts = blog_db.get_all_posts(published_only=True)
    return templates.TemplateResponse(request, "blog_list.html", {"request": request, "posts": posts})

@app.get("/blog/{slug}", response_class=HTMLResponse)
async def blog_post(request: Request, slug: str):
    post = blog_db.get_post_by_slug(slug)
    if not post:
        return HTMLResponse("Post not found", status_code=404)
    
    # Check if published or admin
    if not post['published']:
        # if not published, only allow if login
        try:
             get_current_user(request)
        except HTTPException:
             return HTMLResponse("Post not found", status_code=404)

    # Get recent posts for "Read Next" section
    all_posts = blog_db.get_all_posts(published_only=True)
    recent_posts = [p for p in all_posts if p['id'] != post['id']][:3]

    return templates.TemplateResponse(request, "blog_post.html", {
        "request": request, 
        "post": post,
        "recent_posts": recent_posts
    })

@app.get("/contact", response_class=HTMLResponse)
async def contact_page(request: Request):
    return templates.TemplateResponse(request, "contact.html", {"request": request})

@app.post("/contact", response_class=HTMLResponse)
async def handle_contact(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    subject: str = Form(...),
    message: str = Form(...),
    website_url: str = Form(None) # Honeypot
):
    # 1. Bot Protection (Honeypot)
    if website_url:
        print(f"Bot detected in contact form: {email}")
        return templates.TemplateResponse(request, "contact.html", {
            "request": request,
            "success": "Your message has been sent successfully!" # Fake success for bots
        })

    # 2. Length Validation
    if len(name) > 100 or len(email) > 100 or len(subject) > 200 or len(message) > 5000:
        return templates.TemplateResponse(request, "contact.html", {
            "request": request,
            "error": "Input length exceeded. Please keep your message concise."
        })

    # 3. Simple Rate Limiting (Prevent exact duplicate in short window)
    content_id = hashlib.md5(f"{email}{message}".encode()).hexdigest()
    now = datetime.now().timestamp()
    if content_id in SUBMISSION_CACHE:
        last_time = SUBMISSION_CACHE[content_id]
        if now - last_time < 60: # 1 minute window
            print(f"Blocked duplicate contact submission from {email}")
            return templates.TemplateResponse(request, "contact.html", {
                "request": request,
                "success": "Your message has been sent successfully!" 
            })
    SUBMISSION_CACHE[content_id] = now

    body = f"Name: {name}\nEmail: {email}\nSubject: {subject}\n\nMessage:\n{message}"
    # Save to DB
    db_success = blog_db.create_contact_submission(name, email, subject, message)
    # Optional Email notification
    await send_email(f"Contact Form: {subject}", body, reply_to=email)
    
    success_msg = "Your message has been sent successfully!" if db_success else "There was an error saving your message. Please try again later."
    return templates.TemplateResponse(request, "contact.html", {
        "request": request,
        "success": success_msg
    })

@app.get("/question_form", response_class=HTMLResponse)
async def question_form_page(request: Request):
    return templates.TemplateResponse(request, "question_form.html", {"request": request})

@app.post("/question_form", response_class=HTMLResponse)
async def handle_question_form(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    expected_sql: str = Form(None),
    website_url: str = Form(None) # Honeypot
):
    # 1. Bot Protection (Honeypot)
    if website_url:
        print(f"Bot detected in question form: {email}")
        return templates.TemplateResponse(request, "question_form.html", {
            "request": request,
            "success": "Thank you for the submission!" # Fake success
        })

    # 2. Length Validation
    if len(name) > 100 or len(email) > 100 or len(title) > 200 or len(description) > 5000 or (expected_sql and len(expected_sql) > 5000):
        return templates.TemplateResponse(request, "question_form.html", {
            "request": request,
            "error": "Input length exceeded. Please keep your question concise."
        })

    # 3. Simple Rate Limiting (Prevent exact duplicate in short window)
    content_id = hashlib.md5(f"{email}{description}".encode()).hexdigest()
    now = datetime.now().timestamp()
    if content_id in SUBMISSION_CACHE:
        last_time = SUBMISSION_CACHE[content_id]
        if now - last_time < 60:
            print(f"Blocked duplicate question submission from {email}")
            return templates.TemplateResponse(request, "question_form.html", {
                "request": request,
                "success": "Thank you for the submission!" 
            })
    SUBMISSION_CACHE[content_id] = now

    body = f"From: {name} ({email})\n\nQuestion Title: {title}\n\nDescription:\n{description}\n\nExpected SQL:\n{expected_sql}"
    # Save to DB
    db_success = blog_db.create_question_submission(name, email, title, description, expected_sql)
    # Optional email notification
    await send_email(f"New Question Submission: {title}", body, reply_to=email)
    
    success_msg = "Thank you for the submission! We will review it shortly." if db_success else "There was an error saving your submission. Please try again."
    return templates.TemplateResponse(request, "question_form.html", {
        "request": request,
        "success": success_msg
    })

@app.get("/admin/submissions", response_class=HTMLResponse)
async def admin_submissions(request: Request):
    try:
        user = get_current_user(request)
    except HTTPException:
        return RedirectResponse(url="/admin/login")
        
    contact_submissions = blog_db.get_all_contact_submissions()
    question_submissions = blog_db.get_all_question_submissions()
    
    return templates.TemplateResponse(request, "admin/submissions.html", {
        "request": request, 
        "user": user,
        "contact_submissions": contact_submissions,
        "question_submissions": question_submissions
    })
