import sys
from pathlib import Path
import sqlite3

# Add current directory to sys.path
sys.path.append(".")

from questions import get_questions
from main import load_schema, execute_user_sql

def verify():
    print("Verifying E-commerce Questions...")
    questions = get_questions("ecommerce")
    
    if not questions:
        print("FAIL: No questions found for 'ecommerce' set.")
        return

    print(f"Found {len(questions)} questions.")
    
    for q in questions:
        print(f"Testing Q{q['id']}: {q['title']}")
        try:
            # Load schema
            schema_sql = load_schema(q['schema_file'])
            
            # Execute expected SQL
            rows, cols = execute_user_sql(schema_sql, q['expected_sql'])
            print(f"  -> Success. Result has {len(rows)} rows and columns: {cols}")
        except Exception as e:
            print(f"  -> FAIL: {e}")
            

if __name__ == "__main__":
    verify()
