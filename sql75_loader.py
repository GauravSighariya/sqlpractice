# sql75_loader.py
# Loads and normalises SQL-75 questions from data/sql75_questions.json.
#
# The JSON schema is richer than the flat dict that single_question.html expects,
# so this module bridges the gap: every question is normalised into the same
# shape used by questions.py / questions_db.py so the rest of the codebase needs
# zero changes.
#
# Normalised question shape (mirrors questions.py + questions_db.py):
#   id            int      – numeric ID used in URL /question/<id>
#   title         str
#   difficulty    str      – "Easy" | "Medium" | "Hard"
#   topic         str
#   sub_topic     str      (extra, ignored by template but useful for future UI)
#   description   str
#   schema_file   str      – e.g. "hospital.sql"
#   starter_sql   str | None
#   expected_sql  str
#   company       str | None
#   tags          list[str]
#   companies     list[str]
#   hints         list[str]
#   solution_approaches  list[dict]
#   sample_data   list[dict]
#   schema        dict     – rich schema definition from JSON
#   time_limit_seconds int | None
#   question_id   str      – original string key e.g. "q001"
#   source        str      – always "sql75" for questions from this loader

import json
import logging
from functools import lru_cache
from pathlib import Path

logger = logging.getLogger(__name__)

SQL75_DATA_FILE = Path(__file__).parent / "data" / "sql75_questions.json"

# ─── Internal helpers ────────────────────────────────────────────────────────

import re

def get_question_slug(title: str) -> str:
    """Helper to convert any title into a beautiful, SEO-friendly hyphenated URL slug."""
    slug = title.lower()
    slug = re.sub(r'[^a-z0-9\s-]', '', slug)
    slug = re.sub(r'[\s-]+', '-', slug)
    return slug.strip('-')

def _normalise_question(raw: dict) -> dict:
    """Convert a raw JSON question dict into the canonical flat question dict."""
    return {
        # Core identifiers
        "id":                   raw["id"],
        "question_id":          raw.get("question_id", f"q{raw['id']}"),
        "source":               "sql75",

        # Display fields
        "title":                raw["title"],
        "slug":                 raw.get("slug") or get_question_slug(raw["title"]),
        "difficulty":           raw.get("difficulty", "Easy"),
        "topic":                raw.get("topic", "General"),
        "sub_topic":            raw.get("sub_topic", ""),
        "description":          raw.get("description", ""),
        "company":              raw.get("company") or (raw.get("companies") or [None])[0],
        "companies":            raw.get("companies", []),
        "tags":                 raw.get("tags", []),

        # SQL fields – these are what the /run route and template use
        "schema_file":          raw.get("schema_file", "hospital.sql"),
        "starter_sql":          raw.get("starter_sql"),
        "expected_sql":         raw.get("expected_sql", ""),

        # Rich extras (available to template via question object)
        "hints":                raw.get("hints", []),
        "solution_approaches":  raw.get("solution_approaches", []),
        "sample_data":          raw.get("sample_data", []),
        "schema":               raw.get("schema", {}),
        "test_cases":           raw.get("test_cases", []),
        "time_limit_seconds":   raw.get("time_limit_seconds"),
        "author":               raw.get("author"),
        "created_at":           raw.get("created_at"),
    }


# ─── Public API ───────────────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def _load_raw() -> dict:
    """Load and cache the raw JSON file. Call invalidate_cache() to reload."""
    if not SQL75_DATA_FILE.exists():
        logger.warning(f"SQL75 data file not found: {SQL75_DATA_FILE}")
        return {"set_id": "sql75", "questions": []}
    try:
        with open(SQL75_DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data.get('questions', []))} SQL75 questions from {SQL75_DATA_FILE}")
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse SQL75 JSON: {e}")
        return {"set_id": "sql75", "questions": []}


def invalidate_cache():
    """Clear the LRU cache so the JSON file is re-read on next access.
    Call this after hot-reloading or editing the JSON file at runtime."""
    _load_raw.cache_clear()


def get_set_info() -> dict:
    """Return set-level metadata (title, icon, etc.) for the SQL75 set."""
    raw = _load_raw()
    return {
        "title":        raw.get("title", "SQL 75"),
        "description":  raw.get("description", ""),
        "icon":         raw.get("icon", "fa-database"),
        "schema_locked": raw.get("schema_locked", True),
        "default_schema": raw.get("default_schema", "hospital.sql"),
        "version":      raw.get("version", "1.0.0"),
    }


def get_all_questions() -> list[dict]:
    """Return all SQL75 questions as normalised flat dicts."""
    raw = _load_raw()
    questions = []
    for q in raw.get("questions", []):
        try:
            questions.append(_normalise_question(q))
        except KeyError as e:
            logger.error(f"Skipping malformed SQL75 question (missing field {e}): {q.get('question_id', '?')}")
    return questions


def get_question(question_id: int) -> dict | None:
    """Look up a single SQL75 question by its numeric ID. Returns None if not found."""
    for q in get_all_questions():
        if q["id"] == question_id:
            return q
    return None


def get_question_by_slug(slug: str) -> dict | None:
    """Look up a question by its string question_id (e.g. 'q001')."""
    for q in get_all_questions():
        if q["question_id"] == slug:
            return q
    return None


def get_all_ids() -> list[int]:
    """Return ordered list of all numeric IDs in the SQL75 set."""
    return [q["id"] for q in get_all_questions()]


def as_question_set() -> dict:
    """
    Return the SQL75 question set in the same shape as a QUESTION_SETS entry,
    so it can be merged/iterated alongside existing sets in main.py.
    """
    info = get_set_info()
    return {
        "title":        info["title"],
        "description":  info["description"],
        "icon":         info["icon"],
        "schema_locked": info["schema_locked"],
        "questions":    get_all_questions(),
    }
