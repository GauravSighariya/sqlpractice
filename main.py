# main.py
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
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
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

USE_SUPABASE = os.getenv("USE_SUPABASE", "False").lower() == "true"

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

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
    # Strip comments to robustly check for SELECT
    # 1. Block comments /* ... */
    sql_clean = re.sub(r'/\*.*?\*/', '', user_sql, flags=re.DOTALL)
    # 2. Line comments -- ...
    sql_clean = re.sub(r'--.*', '', sql_clean)
    
    # 3. Restriction: Only allow SELECT
    if not sql_clean.strip().lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    if schema_name == "hospital.sql" and USE_SUPABASE:
        return execute_postgres_sql(user_sql)
    else:
        return execute_sqlite_sql(schema_sql, user_sql)

def execute_sqlite_sql(schema_sql: str, user_sql: str):
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(schema_sql)
        cursor = conn.execute(user_sql)
        rows = cursor.fetchall()
        columns = [d[0] for d in cursor.description] if cursor.description else []
        return rows, columns
    finally:
        conn.close()

def execute_postgres_sql(user_sql: str):
    conn = get_postgres_connection()
    try:
        # Use RealDictCursor to get dictionary-like rows, but we need strictly matching behavior
        # cursor.description is needed for columns
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
            # We strictly need to run in a transaction and rollback to prevent changes
            # However, for SELECTs rollback doesn't matter much, but good practice.
            # If user tries INSERT/UPDATE, it will be rolled back.
            conn.autocommit = False 
            
            cursor.execute(user_sql)
            
            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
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

def normalize_sql(sql: str) -> str:
    """Looser comparison: lowercase, strip trailing semicolons, collapse whitespace."""
    stripped = sql.replace(";", " ;")
    collapsed = " ".join(stripped.split())
    return collapsed.strip(" ;").lower()

@app.get("/Home", response_class=HTMLResponse)
async def home_page(request: Request):
    return templates.TemplateResponse("home.html", {
        "request": request,
        "question_sets": QUESTION_SETS
    })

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
    finally:
        conn.close()

@app.get("/schema_view")
async def get_schema_details(request: Request, name: str):
    try:
        schema_sql = load_schema(name)
        db_schema = get_db_schema(name, schema_sql)
        # Return just the schema list part
        return templates.TemplateResponse("schema_list.html", {
            "request": request,
            "db_schema": db_schema
        })
    except FileNotFoundError:
         return HTMLResponse(f"<div class='p-4 text-red-500'>Schema {name} not found</div>")

def get_available_schemas():
    """List available schema files."""
    return [f.name for f in SCHEMAS_DIR.glob("*.sql")]

@app.get("/", response_class=HTMLResponse)
async def editor(request: Request, set: str = "practice"):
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

    return templates.TemplateResponse("index.html", {
        "request": request,
        "questions": questions,
        "grouped_questions": grouped_questions,
        "default_question": questions[0] if questions else None,
        "current_set": set_info,
        "db_schema": db_schema,
        "current_schema": default_schema,
        "available_schemas": available_schemas
    })

@app.post("/run")
async def run_sql(question_id: int = Form(), user_sql: str = Form(default=""), schema_name: str = Form(default=None)):
    # Special Case: Playground Mode (ID = -1)
    if question_id == -1:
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

    # Standard Question Logic
    question = None
    for q_set in QUESTION_SETS.values():
        for q in q_set["questions"]:
            if q["id"] == question_id:
                question = q
                break
        if question:
            break
            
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
        
        user_set = [tuple(row.values()) if isinstance(row, dict) else tuple(row) for row in user_rows]
        expected_set = [tuple(row.values()) if isinstance(row, dict) else tuple(row) for row in expected_rows]
        # Sort sets to ignore order unless ORDER BY is strict (simplification)
        # But we need row order for some questions. Let's compare list equality.
        correct = (user_set == expected_set) and (user_columns == expected_columns)
    except Exception as e:
        print(f"Expected SQL failed: {e}")
        correct = False

    return {
        "result": result,
        "correct": correct,
        "expected": question["expected_sql"],
    }