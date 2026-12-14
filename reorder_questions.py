import json
from questions import QUESTION_SETS

practice_questions = QUESTION_SETS['practice']['questions']

# Sort config
difficulty_rank = {'Easy': 1, 'Medium': 2, 'Hard': 3}
topic_order = [
    "Basics & Filtering",
    "Aggregation Mastery",
    "Inner Join Mastery",
    "Left Join",
    "Right Join (Simulated)",
    "Self Join",
    "Cross Join",
    "Subqueries & CTEs",
    "Window Functions"
]
topic_rank = {t: i for i, t in enumerate(topic_order)}

def sort_key(q):
    t_rank = topic_rank.get(q.get('topic'), 99)
    d_rank = difficulty_rank.get(q.get('difficulty'), 99)
    # Secondary sort by ID to keep stability
    return (t_rank, d_rank, q.get('id', 0))

sorted_questions = sorted(practice_questions, key=sort_key)

# Generate Output
output = []
output.append("from pathlib import Path")
output.append("")
output.append("QUESTION_SETS = {")
output.append('    "practice": {')
output.append('        "title": "General Practice",')
output.append('        "description": "Standard SQL questions for beginners.",')
output.append('        "icon": "fa-layer-group",')
output.append('        "questions": [')

current_topic = None
for q in sorted_questions:
    if q.get('topic') != current_topic:
        current_topic = q.get('topic')
        output.append(f"            # --- {current_topic} ---")
    
    # Format dict manually for cleanliness
    # Use json.dumps for safe string escaping in descriptions/SQL
    desc = json.dumps(q["description"])
    sql = json.dumps(q["expected_sql"])
    
    output.append("            {")
    output.append(f'                "id": {q["id"]},')
    output.append(f'                "title": "{q["title"]}",')
    output.append(f'                "difficulty": "{q["difficulty"]}",')
    output.append(f'                "description": {desc},')
    output.append(f'                "schema_file": "{q["schema_file"]}",')
    output.append(f'                "expected_sql": {sql},')
    output.append(f'                "topic": "{q["topic"]}"')
    output.append("            },")

output.append('        ]')
output.append('    },')

# Handle Super-70
super70 = QUESTION_SETS['super-70']
output.append('    "super-70": {')
output.append(f'        "title": "{super70["title"]}",')
output.append(f'        "description": "{super70["description"]}",')
output.append(f'        "icon": "{super70["icon"]}",')
output.append('        "questions": [')

for q in super70['questions']:
    desc = json.dumps(q["description"])
    sql = json.dumps(q["expected_sql"])
    output.append("            {")
    output.append(f'                "id": {q["id"]},')
    output.append(f'                "title": "{q["title"]}",')
    output.append(f'                "difficulty": "{q["difficulty"]}",')
    output.append(f'                "description": {desc},')
    output.append(f'                "schema_file": "{q["schema_file"]}",')
    output.append(f'                "expected_sql": {sql},')
    output.append(f'                "topic": "{q["topic"]}"')
    output.append("            },")

output.append('        ]')
output.append('    }')
output.append('}')
output.append('')
output.append('# Helper to get all questions for a specific set ID (or default)')
output.append('def get_questions(set_id="practice"):')
output.append('    return QUESTION_SETS.get(set_id, QUESTION_SETS["practice"])["questions"]')
output.append('')
output.append('def get_question_set_info(set_id="practice"):')
output.append('    data = QUESTION_SETS.get(set_id, QUESTION_SETS["practice"])')
output.append('    return {')
output.append('        "id": set_id,')
output.append('        "title": data["title"],')
output.append('        "description": data["description"],')
output.append('        "icon": data.get("icon", "fa-database")')
output.append('    }')
output.append('')
output.append('# Temporary backward compatibility')
output.append('QUESTIONS = QUESTION_SETS["practice"]["questions"]')

print("\n".join(output))

