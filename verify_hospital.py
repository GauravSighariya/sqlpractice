import sys
from pathlib import Path
import sqlite3

# Add current directory to sys.path
sys.path.append(".")

from questions import get_questions
from main import load_schema, execute_user_sql

def verify():
    print("Verifying Hospital Questions...")
    
    sets_to_test = ["practice", "super-70"]
    
    for set_id in sets_to_test:
        print(f"\nScanning set: {set_id}")
        questions = get_questions(set_id)
        
        if not questions:
            print(f"FAIL: No questions found for '{set_id}' set.")
            continue

        success_count = 0
        for q in questions:
            # Only test hospital questions
            if q.get("schema_file") != "hospital.sql":
                continue
                
            print(f"Testing Q{q['id']}: {q['title']}")
            try:
                # Load schema
                schema_sql = load_schema(q['schema_file'])
                
                # Execute expected SQL
                rows, cols = execute_user_sql(schema_sql, q['expected_sql'])
                print(f"  -> Success. Result has {len(rows)} rows.")
                success_count += 1
            except Exception as e:
                print(f"  -> FAIL: {e}")
                print(f"     SQL: {q['expected_sql']}")
        print(f"Set {set_id}: {success_count} questions passed.")
        

if __name__ == "__main__":
    verify()
