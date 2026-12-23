# questions.py
from pathlib import Path

QUESTION_SETS = {
    "practice": {
        "title": "SQL Practice",
        "description": "Standard SQL questions for beginners.",
        "icon": "fa-layer-group",
        "questions": [
            # --- 1. Basics & Filtering ---
            {
                "id": 1,
                "title": "Select All Patients",
                "difficulty": "Easy",
                "description": "Retrieve all columns from the patients table use limit 1.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients limit 1;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 2,
                "title": "Filter by Province id",
                "difficulty": "Easy",
                "description": "Get first_name, last_name and city of patients from Ontario ('ON').",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, last_name, city FROM patients WHERE province_id = 'ON';",
                "topic": "Basics & Filtering"
            },
            {
                "id": 3,
                "title": "Distinct Cities",
                "difficulty": "Easy",
                "description": "List unique city names from the patients table.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT city FROM patients;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 4,
                "title": "Sort by Height",
                "difficulty": "Easy",
                "description": "List patients' first_name and height, sorted by height in descending order.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, height FROM patients ORDER BY height DESC;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 5,
                "title": "Pattern Matching",
                "difficulty": "Easy",
                "description": "Find patients whose first_name starts with 'J'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE first_name LIKE 'J%';",
                "topic": "Basics & Filtering"
            },
            {
                "id": 6,
                "title": "Age Range with BETWEEN",
                "difficulty": "Easy",
                "description": "Find patients born between 1980 and 1990 (inclusive). Birth date is stored in the format YYYY-MM-DD.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE birth_date BETWEEN '1980-01-01' AND '1990-12-31';",
                "topic": "Basics & Filtering"
            },
            {
                "id": 7,
                "title": "Complex Filtering (IN)",
                "difficulty": "Easy",
                "description": "Find patients who live in Ontario ('ON') or Quebec ('QC').",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE province_id IN ('ON', 'QC');",
                "topic": "Basics & Filtering"
            },
            {
                "id": 8,
                "title": "Nulls Last Sorting",
                "difficulty": "Medium",
                "description": "List patients' first_name and allergies. Sort by allergies ascending, putting NULLs at the end.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, allergies FROM patients ORDER BY allergies ASC NULLS LAST;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 9,
                "title": "BMI Category Case",
                "difficulty": "Medium",
                "description": "Show first_name, weight, height, and a calculated column 'category' based on weight: >80 is 'Heavy', <60 is 'Light', else 'Medium'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, weight, height, CASE WHEN weight > 80 THEN 'Heavy' WHEN weight < 60 THEN 'Light' ELSE 'Medium' END AS category FROM patients;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 10,
                "title": "Patients with no city information",
                "difficulty": "Medium",
                "description": "List patients (first_name, last_name) who do not have a city recorded (city IS NULL).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, last_name FROM patients WHERE city IS NULL;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 11,
                "title": "Heaviest Patient Per City",
                "difficulty": "Hard",
                "description": "Show the city, patient's first_name, and their weight for the heaviest patient in each city.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT city, first_name, weight FROM patients p WHERE weight = (SELECT MAX(weight) FROM patients WHERE city = p.city);",
                "topic": "Basics & Filtering"
            },
            {
                "id": 12,
                "title": "Oldest Patients By Gender",
                "difficulty": "Hard",
                "description": "For each gender, list the first_name and birth_date of the oldest patient(s).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, birth_date, gender FROM patients p1 WHERE birth_date = (SELECT MIN(birth_date) FROM patients p2 WHERE p2.gender = p1.gender);",
                "topic": "Basics & Filtering"
            },
            {
                "id": 13,
                "title": "Patients with Long Names",
                "difficulty": "Hard",
                "description": "Show first_name and last_name of patients where the combined length exceeds 25 characters.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, last_name FROM patients WHERE LENGTH(first_name) + LENGTH(last_name) > 25;",
                "topic": "Basics & Filtering"
            },

            # --- 2. Aggregation Mastery ---
            {
                "id": 14,
                "title": "Count Patients",
                "difficulty": "Easy",
                "description": "Count total number of patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT COUNT(*) FROM patients;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 15,
                "title": "Average Height",
                "difficulty": "Easy",
                "description": "Calculate the average height of all patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT AVG(height) FROM patients;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 16,
                "title": "Min Weight",
                "difficulty": "Easy",
                "description": "Find the minimum weight of any patient.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT MIN(weight) FROM patients;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 17,
                "title": "Max Weight per Gender",
                "difficulty": "Medium",
                "description": "Show gender and the maximum weight for that gender.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT gender, MAX(weight) FROM patients GROUP BY gender;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 18,
                "title": "Admissions Count by Doctor",
                "difficulty": "Medium",
                "description": "Count how many admissions each doctor has attended.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT attending_doctor_id, COUNT(*) FROM admissions GROUP BY attending_doctor_id;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 19,
                "title": "High Admission Doctors",
                "difficulty": "Medium",
                "description": "Show each attending_doctor_id that has more than 1 admission (use the HAVING clause).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT attending_doctor_id FROM admissions GROUP BY attending_doctor_id HAVING COUNT(*) > 1;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 20,
                "title": "Total Cost per Patient",
                "difficulty": "Medium",
                "description": "Calculate total admission_cost for each patient_id.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT patient_id, SUM(admission_cost) FROM admissions GROUP BY patient_id;",
                "topic": "Aggregation Mastery"
            },
            
            {
                "id": 21,
                "title": "Tall Provinces",
                "difficulty": "Hard",
                "description": "Show province_id and average height for provinces where the average height is greater than 170.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT province_id, AVG(height) FROM patients GROUP BY province_id HAVING AVG(height) > 170;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 22,
                "title": "Expensive Doctors",
                "difficulty": "Hard",
                "description": "Show the attending_doctor_id and total admission_cost for doctors whose admissions total over 50000.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT attending_doctor_id, SUM(admission_cost) FROM admissions GROUP BY attending_doctor_id HAVING SUM(admission_cost) > 50000;",
                "topic": "Aggregation Mastery"
            },
            {
                "id": 23,
                "title": "Busy Days",
                "difficulty": "Hard",
                "description": "List admission_date and the count of admissions for days with more than 5 admissions. Order by count descending.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT admission_date, COUNT(*) FROM admissions GROUP BY admission_date HAVING COUNT(*) > 5 ORDER BY COUNT(*) DESC;",
                "topic": "Aggregation Mastery"
            },


            # --- 3. Inner Join Mastery ---
            # EASY (3 questions)
            {
                "id": 24,
                "title": "Patient Province Names",
                "difficulty": "Easy",
                "description": "Show first_name, last_name, and province_name for all patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, p.last_name, n.province_name FROM patients p JOIN province_names n ON p.province_id = n.province_id;",
                "topic": "Inner Join Mastery"
            },
            {
                "id": 25,
                "title": "Admissions and Patients",
                "difficulty": "Easy",
                "description": "Show admission_id, admission_date, and the patient's first_name for every admission.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, a.admission_date, p.first_name FROM admissions a JOIN patients p ON a.patient_id = p.patient_id;",
                "topic": "Inner Join Mastery"
            },
            {
                "id": 26,
                "title": "Doctors and Admissions",
                "difficulty": "Easy",
                "description": "Show admission_id and the attending doctor's last_name.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, d.last_name FROM admissions a JOIN doctors d ON a.attending_doctor_id = d.doctor_id;",
                "topic": "Inner Join Mastery"
            },

            # MEDIUM (3 questions)
            {
                "id": 27,
                "title": "Admissions for 'Cardiologist'",
                "difficulty": "Medium",
                "description": "Show admission_id, patient_id, and doctor's last_name for admissions attended by a 'Cardiologist'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, a.patient_id, d.last_name FROM admissions a JOIN doctors d ON a.attending_doctor_id = d.doctor_id WHERE d.specialty = 'Cardiologist';",
                "topic": "Inner Join Mastery"
            },
            {
                "id": 28,
                "title": "Ontario Patients Admissions",
                "difficulty": "Medium",
                "description": "Show admission_id, admission_date, and patient's city for patients from 'ON' (Ontario).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, a.admission_date, p.city FROM admissions a JOIN patients p ON a.patient_id = p.patient_id WHERE p.province_id = 'ON';",
                "topic": "Inner Join Mastery"
            },
            {
                "id": 29,
                "title": "Full Admission Details",
                "difficulty": "Medium",
                "description": "Show patient first_name, diagnosis, and attending doctor's last_name for all admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, a.diagnosis, d.last_name FROM admissions a JOIN patients p ON a.patient_id = p.patient_id JOIN doctors d ON a.attending_doctor_id = d.doctor_id;",
                "topic": "Inner Join Mastery"
            },

            # HARD (3 questions)
            {
                "id": 30,
                "title": "Total Cost by Province",
                "difficulty": "Hard",
                "description": "Calculate the total admission_cost for all patients in each province. Show province_name and the total cost aliased as 'total_cost'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, SUM(a.admission_cost) as total_cost FROM admissions a JOIN patients p ON a.patient_id = p.patient_id JOIN province_names n ON p.province_id = n.province_id GROUP BY n.province_name;",
                "topic": "Inner Join Mastery"
            },
            {
                "id": 31,
                "title": "Expensive Admissions Details",
                "difficulty": "Hard",
                "description": "Show patient first_name, doctor last_name, and diagnosis for admissions costing more than 5000.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, d.last_name, a.diagnosis FROM admissions a JOIN patients p ON a.patient_id = p.patient_id JOIN doctors d ON a.attending_doctor_id = d.doctor_id WHERE a.admission_cost > 5000;",
                "topic": "Inner Join Mastery"
            },
            {
                "id": 32,
                "title": "Doctors with Ontario Patients",
                "difficulty": "Hard",
                "description": "List distinct first_name and last_name of doctors who have treated patients from 'Ontario'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT d.first_name, d.last_name FROM doctors d JOIN admissions a ON d.doctor_id = a.attending_doctor_id JOIN patients p ON a.patient_id = p.patient_id JOIN province_names n ON p.province_id = n.province_id WHERE n.province_name = 'Ontario';",
                "topic": "Inner Join Mastery"
            },

            # --- 4-7. Other Joins ---
            # --- 4. Left Join ---
            
            {
                "id": 33,
                "title": "All Doctors (Left)",
                "difficulty": "Easy",
                "description": "Show the last_name of all doctors and their admission_id. Keep doctors with no admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, a.admission_id FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id;",
                "topic": "Left Join"
            },
            {
                "id": 34,
                "title": "Provinces / Patients (Left)",
                "difficulty": "Easy",
                "description": "Show the province_name of all provinces and their patients' first_name. Keep provinces with no patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, p.first_name FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id;",
                "topic": "Left Join"
            },
            {
                "id": 35,
                "title": "Patients No Admissions Only",
                "difficulty": "Easy",
                "description": "Find patients who have never been admitted using a LEFT JOIN and filtering where admission_id IS NULL.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, p.last_name FROM patients p LEFT JOIN admissions a ON p.patient_id = a.patient_id WHERE a.admission_id IS NULL;",
                "topic": "Left Join"
            },
             {
                "id": 36,
                "title": "Doctors No Admissions Only",
                "difficulty": "Medium",
                "description": "Find doctors who have never attended an admission (using LEFT JOIN).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.first_name, d.last_name FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id WHERE a.admission_id IS NULL;",
                "topic": "Left Join"
            },
            {
                "id": 37,
                "title": "Patients / Admissions (Left)",
                "difficulty": "Medium",
                "description": "Show the first_name of all patients and their admission_id. Keep patients with no admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, a.admission_id FROM patients p LEFT JOIN admissions a ON p.patient_id = a.patient_id;",
                "topic": "Left Join"
            },
            {
                "id": 38,
                "title": "Province Count (Left)",
                "difficulty": "Hard",
                "description": "Count patients per province_name, including provinces with 0 patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, COUNT(p.patient_id) FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id GROUP BY n.province_name;",
                "topic": "Left Join"
            },
            {
                "id": 39,
                "title": "Doctor Admission Cost (Left)",
                "difficulty": "Hard",
                "description": "Total admission cost per doctor, including 0 for those with no admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, COALESCE(SUM(a.admission_cost), 0) FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id GROUP BY d.last_name;",
                "topic": "Left Join"
            },
             {
                "id": 40,
                "title": "Patient diagnosis list",
                "difficulty": "Hard",
                "description": "Show the patient's first_name and their diagnosis. If valid, show diagnosis, else 'Healthy'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, COALESCE(a.diagnosis, 'Healthy') FROM patients p LEFT JOIN admissions a ON p.patient_id = a.patient_id;",
                "topic": "Left Join"
            },

            # --- 5. Right Join (Simulated) ---
            
            {
                "id": 42,
                "title": "Admissions / Patients (Right)",
                "difficulty": "Easy",
                "description": "Show the first_name of all patients and their admission_id, including patients with no admissions (use patients LEFT JOIN admissions).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, a.admission_id FROM patients p LEFT JOIN admissions a ON p.patient_id = a.patient_id;",
                "topic": "Right Join (Simulated)"
            },
             {
                "id": 43,
                "title": "Provinces / Patients (Right)",
                "difficulty": "Easy",
                "description": "Show the province_name of all provinces and any patients' first_name (Province Left Join Patients).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, p.first_name FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 44,
                "title": "All Allergies",
                "difficulty": "Easy",
                "description": "List all unique, non-null allergies from the patients table. Use a LEFT JOIN between patients and admissions on patient_id to keep full patient context, and exclude rows where allergies is NULL.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT p.allergies FROM patients p LEFT JOIN admissions a ON p.patient_id = a.patient_id WHERE p.allergies IS NOT NULL;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 45,
                "title": "Docs with 0 Admissions",
                "difficulty": "Medium",
                "description": "Find doctors with no admissions (Doctors Left Join Admissions).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id WHERE a.admission_id IS NULL;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 46,
                "title": "Admissions / Doctors (Right)",
                "difficulty": "Medium",
                "description": "Show the last_name of all doctors and their admission_id, including doctors with no admissions (use doctors LEFT JOIN admissions).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, a.admission_id FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 47,
                "title": "Province Patient Count",
                "difficulty": "Hard",
                "description": "Count the number of patients in each province, including provinces with zero patients (use province_names LEFT JOIN patients).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, COUNT(p.patient_id) FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id GROUP BY n.province_name;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 48,
                "title": "Avg Weight per Province",
                "difficulty": "Hard",
                "description": "Calculate the average patient weight for each province, including provinces with zero patients (which will return NULL).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, AVG(p.weight) FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id GROUP BY n.province_name;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 49,
                "title": "Max Admission Cost per Doctor (All Doctors)",
                "difficulty": "Hard",
                "description": "Find the maximum admission cost for each doctor, including doctors with no admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, MAX(a.admission_cost) FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id GROUP BY d.last_name;",
                "topic": "Right Join (Simulated)"
            },
            # --- 6. Self Join ---
            {
                "id": 50,
                "title": "Same Last Name",
                "difficulty": "Easy",
                "description": "Find pairs of patients with the same last name (but different counts). Show first_name of both.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p1.first_name, p2.first_name, p1.last_name FROM patients p1 JOIN patients p2 ON p1.last_name = p2.last_name WHERE p1.patient_id < p2.patient_id;",
                "topic": "Self Join"
            },
            {
                "id": 51,
                "title": "Same Doctor Specialty",
                "difficulty": "Easy",
                "description": "Find pairs of doctors who have the same specialty.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d1.last_name, d2.last_name, d1.specialty FROM doctors d1 JOIN doctors d2 ON d1.specialty = d2.specialty WHERE d1.doctor_id < d2.doctor_id;",
                "topic": "Self Join"
            },
            {
                "id": 52,
                "title": "Same Province (Simulated)",
                "difficulty": "Easy",
                "description": "Find pairs of patients living in 'ON'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p1.first_name, p2.first_name FROM patients p1 JOIN patients p2 ON p1.province_id = p2.province_id WHERE p1.province_id = 'ON' AND p1.patient_id < p2.patient_id;",
                "topic": "Self Join"
            },
            {
                "id": 53,
                "title": "Same City Pair",
                "difficulty": "Medium",
                "description": "Find pairs of patients who live in the same city. Show the first patient's first_name as 'patient1', the second patient's first_name as 'patient2', and city.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p1.first_name AS patient1, p2.first_name AS patient2, p1.city FROM patients p1 JOIN patients p2 ON p1.city = p2.city WHERE p1.patient_id < p2.patient_id;",
                "topic": "Self Join"
            },
            {
                "id": 54,
                "title": "Doctors Same First Name",
                "difficulty": "Medium",
                "description": "Find pairs of doctors with same first name.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d1.last_name, d2.last_name FROM doctors d1 JOIN doctors d2 ON d1.first_name = d2.first_name WHERE d1.doctor_id < d2.doctor_id;",
                "topic": "Self Join"
            },
             {
                "id": 55,
                "title": "Admissions Same Day",
                "difficulty": "Medium",
                "description": "Find pairs of admissions that happened on the same day.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a1.admission_id, a2.admission_id, a1.admission_date FROM admissions a1 JOIN admissions a2 ON a1.admission_date = a2.admission_date WHERE a1.admission_id < a2.admission_id;",
                "topic": "Self Join"
            },
            {
                "id": 56,
                "title": "Same Diagnosis Pair",
                "difficulty": "Hard",
                "description": "Find admission pairs with same diagnosis but different doctors.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a1.admission_id, a2.admission_id, a1.diagnosis FROM admissions a1 JOIN admissions a2 ON a1.diagnosis = a2.diagnosis WHERE a1.attending_doctor_id != a2.attending_doctor_id AND a1.admission_id < a2.admission_id;",
                "topic": "Self Join"
            },
            {
                "id": 57,
                "title": "Chain of Doctors",
                "difficulty": "Hard",
                "description": "Find triples of doctors (A,B,C) where A and B have same specialty, B and C have same first_name (Theoretical).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d1.last_name, d2.last_name, d3.last_name FROM doctors d1 JOIN doctors d2 ON d1.specialty = d2.specialty JOIN doctors d3 ON d2.first_name = d3.first_name WHERE d1.doctor_id != d2.doctor_id AND d2.doctor_id != d3.doctor_id;",
                "topic": "Self Join"
            },
            {
                "id": 58,
                "title": "Reciprocal Pairs",
                "difficulty": "Hard",
                "description": "Find pairs where Patient A has same height as Patient B, and A is heavier than B.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p1.first_name, p2.first_name FROM patients p1 JOIN patients p2 ON p1.height = p2.height WHERE p1.weight > p2.weight AND p1.patient_id != p2.patient_id;",
                "topic": "Self Join"
            },

            # --- 7. Cross Join ---
            {
                "id": 59,
                "title": "Province Pairs (Cross Join)",
                "difficulty": "Easy",
                "description": "Use a CROSS JOIN to pair every province_name in province_names with every other province_name (including itself).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n1.province_name, n2.province_name FROM province_names n1 CROSS JOIN province_names n2;",
                "topic": "Cross Join"
            },
             {
                "id": 60,
                "title": "Gender x Province",
                "difficulty": "Easy",
                "description": "Show all combinations of gender (from distinct patients) and province names.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT p.gender, n.province_name FROM patients p CROSS JOIN province_names n;",
                "topic": "Cross Join"
            },
            {
                "id": 61,
                "title": "Specialty x City",
                "difficulty": "Easy",
                "description": "Show all combinations of doctor specialty and distinct patient city.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT d.specialty, p.city FROM doctors d CROSS JOIN patients p;",
                "topic": "Cross Join"
            },
            {
                "id": 62,
                "title": "Doctors and Provinces",
                "difficulty": "Medium",
                "description": "Show a Cartesian product of doctors and province_names.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, n.province_name FROM doctors d CROSS JOIN province_names n;",
                "topic": "Cross Join"
            },
            {
                "id": 63,
                "title": "All Possible Admissions",
                "difficulty": "Medium",
                "description": "Generate all possible pairings of patient first_name and doctor last_name using a CROSS JOIN.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, d.last_name FROM patients p CROSS JOIN doctors d;",
                "topic": "Cross Join"
            },
            {
                "id": 64,
                "title": "Matrix: Height vs Weight",
                "difficulty": "Medium",
                "description": "Show combinations of all distinct heights and all distinct weights.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT p1.height, p2.weight FROM patients p1 CROSS JOIN patients p2;",
                "topic": "Cross Join"
            },
            {
                "id": 65,
                "title": "Schedule Matrix",
                "difficulty": "Hard",
                "description": "Generate a schedule slot for every doctor for every day in a specific month (simulated with admissions dates).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT d.last_name, a.admission_date FROM doctors d CROSS JOIN admissions a;",
                "topic": "Cross Join"
            },
            {
                "id": 66,
                "title": "Full Diagnostic Matrix",
                "difficulty": "Hard",
                "description": "Every patient paired with every diagnosis ever recorded.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, a.diagnosis FROM patients p CROSS JOIN admissions a GROUP BY p.first_name, a.diagnosis;",
                "topic": "Cross Join"
            },
             {
                "id": 67,
                "title": "Province-Specialty Grid",
                "difficulty": "Hard",
                "description": "Grid of all provinces and all doctor specialties.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, DISTINCT d.specialty FROM province_names n CROSS JOIN doctors d;",
                "topic": "Cross Join"
            },

            # --- 8. Subqueries ---
            {
                "id": 68,
                "title": "Tallest Patient",
                "difficulty": "Easy",
                "description": "Show first_name and last_name of the patient(s) with the maximum height.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, last_name FROM patients WHERE height = (SELECT MAX(height) FROM patients);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 69,
                "title": "Doctors with Admissions",
                "difficulty": "Easy",
                "description": "Show all columns for doctors who have attended at least one admission (using IN).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM doctors WHERE doctor_id IN (SELECT attending_doctor_id FROM admissions);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 70,
                "title": "Patients Never Admitted",
                "difficulty": "Easy",
                "description": "Show all columns for patients who have never been admitted (using NOT IN).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE patient_id NOT IN (SELECT patient_id FROM admissions);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 71,
                "title": "Above Average Height",
                "difficulty": "Medium",
                "description": "Find patients taller than the average height of all patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE height > (SELECT AVG(height) FROM patients);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 72,
                "title": "Average Weight Range",
                "difficulty": "Medium",
                "description": "Find patients whose weight is within +/- 10kg of the average weight.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE weight BETWEEN (SELECT AVG(weight)-10 FROM patients) AND (SELECT AVG(weight)+10 FROM patients);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 73,
                "title": "Costly Admissions",
                "difficulty": "Medium",
                "description": "Find admissions where the cost is more than 1.5 times the average admission cost.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM admissions WHERE admission_cost > (SELECT AVG(admission_cost) FROM admissions) * 1.5;",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 74,
                "title": "Patients with Admissions (Exists)",
                "difficulty": "Hard",
                "description": "Find patients who have at least one admission using EXISTS.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients p WHERE EXISTS (SELECT 1 FROM admissions a WHERE a.patient_id = p.patient_id);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 75,
                "title": "Scalar Subquery Select",
                "difficulty": "Hard",
                "description": "Select patient first_name and the total count of their admissions as a column aliased 'admission_count'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, (SELECT COUNT(*) FROM admissions a WHERE a.patient_id = p.patient_id) AS admission_count FROM patients p;",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 76,
                "title": "Correlated Subquery: Highest Cost",
                "difficulty": "Hard",
                "description": "Find the admission with the highest cost for each patient.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM admissions a1 WHERE admission_cost = (SELECT MAX(admission_cost) FROM admissions a2 WHERE a2.patient_id = a1.patient_id);",
                "topic": "Subqueries & CTEs"
            },
            
            # Additional Subqueries & CTE Questions
            {
                "id": 87,
                "title": "Non-Correlated Subquery Count",
                "difficulty": "Easy",
                "company": "Deloitte",
                "description": "Count the total number of admissions using a subquery in the SELECT clause. Alias the result as 'total_admissions'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT (SELECT COUNT(*) FROM admissions) as total_admissions;",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 88,
                "title": "2nd Highest Salary",
                "difficulty": "Medium",
                "company": "Infosys",
                "description": "Find the second highest salary from the employees table using a subquery.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 89,
                "title": "Employees Above Overall Average",
                "difficulty": "Medium",
                "company": "TCS",
                "description": "Find all employees whose salary is above the overall average salary.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees WHERE salary > (SELECT AVG(salary) FROM employees);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 90,
                "title": "EXISTS for Departments with Employees",
                "difficulty": "Medium",
                "company": "Infosys",
                "description": "Find all departments that have at least one employee using EXISTS. Return all columns from the departments table (dept_id, dept_name, location_id).",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM departments d WHERE EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.dept_id);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 91,
                "title": "IN Subquery for Multiple Departments",
                "difficulty": "Medium",
                "company": "Deloitte",
                "description": "Find all employees who work in departments located in 'Ahmedabad' or 'Danapur' using IN with a subquery.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees WHERE dept_id IN (SELECT d.dept_id FROM departments d JOIN locations l ON d.location_id = l.location_id WHERE l.city IN ('Ahmedabad', 'Danapur'));",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 92,
                "title": "Derived Table (Subquery in FROM)",
                "difficulty": "Medium",
                "company": "TCS",
                "description": "Use a derived table to find the average salary per department, then filter for departments with avg salary > 50000.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT dept_id, avg_salary FROM (SELECT dept_id, AVG(salary) as avg_salary FROM employees GROUP BY dept_id) AS dept_avg WHERE avg_salary > 50000;",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 93,
                "title": "Correlated Subquery for Department Max",
                "difficulty": "Hard",
                "company": "Deloitte",
                "description": "Find all employees whose salary equals the maximum salary in their department using a correlated subquery.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees e WHERE salary = (SELECT MAX(salary) FROM employees WHERE dept_id = e.dept_id);",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 94,
                "title": "ALL/ANY for Salary Comparison",
                "difficulty": "Hard",
                "company": "Infosys",
                "description": "Find employees whose salary is greater than ALL salaries in the 'Sales' department.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees WHERE salary > (SELECT MAX(salary) FROM employees WHERE dept_id IN (SELECT dept_id FROM departments WHERE dept_name = 'Sales'));",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 95,
                "title": "Simple CTE for Recursive Hierarchy",
                "difficulty": "Hard",
                "company": "TCS",
                "description": "Use a recursive CTE to display the employee hierarchy starting from top-level managers (where manager_id IS NULL).",
                "schema_file": "employees.sql",
                "expected_sql": "WITH RECURSIVE hierarchy AS (SELECT emp_id, name, manager_id FROM employees WHERE manager_id IS NULL UNION ALL SELECT e.emp_id, e.name, e.manager_id FROM employees e JOIN hierarchy h ON e.manager_id = h.emp_id) SELECT * FROM hierarchy;",
                "topic": "Subqueries & CTEs"
            },
            {
                "id": 96,
                "title": "CTE for Median Salary",
                "difficulty": "Hard",
                "company": "Infosys",
                "description": "Use a CTE with window functions to calculate the median salary across all employees. Alias the output column as 'median_salary'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH ranked_salaries AS (SELECT salary, ROW_NUMBER() OVER (ORDER BY salary) as rn, COUNT(*) OVER() as total_count FROM employees) SELECT AVG(salary) as median_salary FROM ranked_salaries WHERE rn IN ((total_count + 1) / 2, (total_count + 2) / 2);",
                "topic": "Subqueries & CTEs"
            },

            

            # --- 9. Window Functions ---
            {
                "id": 77,
                "title": "Row Number Costs",
                "difficulty": "Easy",
                "description": "Show admission_id and cost, with a row number ordered by cost descending.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT admission_id, admission_cost, ROW_NUMBER() OVER(ORDER BY admission_cost DESC) FROM admissions;",
                "topic": "Window Functions"
            },
            {
                "id": 78,
                "title": "Total Count Window",
                "difficulty": "Easy",
                "description": "List all patients with a column showing the total count of patients in the table.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT *, COUNT(*) OVER() FROM patients;",
                "topic": "Window Functions"
            },
            {
                "id": 86,
                "title": "Rank by Height",
                "difficulty": "Easy",
                "description": "Show first_name, height, and rank (RANK()) of patients ordered by height.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, height, RANK() OVER(ORDER BY height) FROM patients;",
                "topic": "Window Functions"
            },
            {
                "id": 79,
                "title": "Weight Quartiles",
                "difficulty": "Medium",
                "description": "Divide patients into 4 groups (quartiles) based on weight using NTILE(4).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT patient_id, weight, NTILE(4) OVER(ORDER BY weight) FROM patients;",
                "topic": "Window Functions"
            },
            {
                "id": 80,
                "title": "Row Number by Height",
                "difficulty": "Medium",
                "description": "Rank patients by height (tallest to shortest) using ROW_NUMBER(). Show first_name, height, and the row number aliased as 'rnk'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, height, ROW_NUMBER() OVER(ORDER BY height DESC) as rnk FROM patients;",
                "topic": "Window Functions"
            },
            {
                "id": 81,
                "title": "Rank vs Dense Rank",
                "difficulty": "Medium",
                "description": "Rank patients by weight. Show first_name, weight, RANK() aliased as 'rk', and DENSE_RANK() aliased as 'dr'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, weight, RANK() OVER(ORDER BY weight DESC) as rk, DENSE_RANK() OVER(ORDER BY weight DESC) as dr FROM patients;",
                "topic": "Window Functions"
            },
            {
                "id": 82,
                "title": "Most Recent Admission (row_number)",
                "difficulty": "Hard",
                "description": "Find the most recent admission for each patient using Window Functions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM (SELECT *, ROW_NUMBER() OVER(PARTITION BY patient_id ORDER BY admission_date DESC) as rn FROM admissions) WHERE rn = 1;",
                "topic": "Window Functions"
            },
            {
                "id": 83,
                "title": "Running Total Cost",
                "difficulty": "Hard",
                "description": "Calculate the running total of admission costs ordered by admission_date. Show admission_date, admission_cost, and the running total aliased as 'running_total'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT admission_date, admission_cost, SUM(admission_cost) OVER(ORDER BY admission_date) as running_total FROM admissions;",
                "topic": "Window Functions"
            },
            {
                "id": 84,
                "title": "Next Admission Date (LEAD)",
                "difficulty": "Hard",
                "description": "For each admission, show patient_id, admission_date, and the date of the *next* admission for the same patient aliased as 'next_admission'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT patient_id, admission_date, LEAD(admission_date) OVER(PARTITION BY patient_id ORDER BY admission_date) as next_admission FROM admissions;",
                "topic": "Window Functions"
            },
            {
                "id": 85,
                "title": "Moving Average Cost",
                "difficulty": "Hard",
                "description": "Calculate a 3-period moving average of admission costs (current row and 2 preceding). Show admission_date, admission_cost, and the moving average aliased as 'moving_avg'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT admission_date, admission_cost, AVG(admission_cost) OVER(ORDER BY admission_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) as moving_avg FROM admissions;",
                "topic": "Window Functions"
            }
            
        ]
    },
    "super-hard-10": {
        "title": "Super Hard 10",
        "description": "10 extremely challenging case study SQL questions combining advanced concepts.",
        "icon": "fa-brain",
        "questions": [
            {
                "id": 201,
                "title": "Critical Care Readmission Analysis",
                "difficulty": "Hard",
                "description": """The hospital wants to identify high-risk patients who were readmitted within 30 days.

Find patients who had multiple admissions where the time between discharge and next admission was 30 days or less. Show:
- Patient first and last name
- Number of readmissions aliased as 'readmission_count'
- Total admission cost across all visits aliased as 'total_cost'
- Most frequent diagnosis aliased as 'most_frequent_diagnosis'

Order by total cost descending.
Hint: Use self-joins on admissions table with date calculations.""",
                "schema_file": "hospital.sql",
                "expected_sql": """SELECT p.first_name, p.last_name, COUNT(DISTINCT a1.admission_id) AS readmission_count, SUM(a1.admission_cost) AS total_cost, a1.diagnosis AS most_frequent_diagnosis
FROM patients p
JOIN admissions a1 ON p.patient_id = a1.patient_id
JOIN admissions a2 ON p.patient_id = a2.patient_id AND a1.admission_id < a2.admission_id AND JULIANDAY(a2.admission_date) - JULIANDAY(a1.discharge_date) <= 30
GROUP BY p.patient_id, p.first_name, p.last_name, a1.diagnosis
ORDER BY total_cost DESC;""",
                "topic": "Advanced Analytics"
            },
            {
                "id": 202,
                "title": "Doctor Workload Distribution",
                "difficulty": "Hard",
                "description": """Hospital administration needs to balance doctor workloads.

Identify doctors whose patient load is more than 20% above their specialty's average. Show:
- Doctor name aliased as 'doctor_name' and specialty
- Their patient count aliased as 'patient_count'
- Specialty average patient count aliased as 'specialty_avg'
- Percentage above average aliased as 'percent_above_avg'

Only include doctors with at least 5 patients.
Hint: Use subqueries or CTEs to calculate specialty averages.""",
                "schema_file": "hospital.sql",
                "expected_sql": """WITH specialty_avg AS (
    SELECT d.specialty, AVG(patient_count) AS avg_patients
    FROM (
        SELECT d.doctor_id, d.specialty, COUNT(DISTINCT a.patient_id) AS patient_count
        FROM doctors d
        LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id
        GROUP BY d.doctor_id, d.specialty
    ) AS doc_counts
    GROUP BY specialty
)
SELECT d.first_name || ' ' || d.last_name AS doctor_name, d.specialty, COUNT(DISTINCT a.patient_id) AS patient_count, sa.avg_patients AS specialty_avg, ROUND(((COUNT(DISTINCT a.patient_id) - sa.avg_patients) / sa.avg_patients) * 100, 2) AS percent_above_avg
FROM doctors d
JOIN admissions a ON d.doctor_id = a.attending_doctor_id
JOIN specialty_avg sa ON d.specialty = sa.specialty
GROUP BY d.doctor_id, d.first_name, d.last_name, d.specialty, sa.avg_patients
HAVING COUNT(DISTINCT a.patient_id) >= 5 AND COUNT(DISTINCT a.patient_id) > sa.avg_patients * 1.2
ORDER BY percent_above_avg DESC;""",
                "topic": "Workload Analysis"
            },
            {
                "id": 203,
                "title": "Province Healthcare Cost Inequality",
                "difficulty": "Hard",
                "description": """Analyze healthcare cost disparities across provinces.

Find provinces where the average admission cost for patients WITH allergies is at least 15% higher than for patients WITHOUT allergies. Show:
- Province name
- Average cost for patients with allergies aliased as 'avg_cost_with_allergies'
- Average cost for patients without allergies aliased as 'avg_cost_without_allergies'
- Cost difference percentage aliased as 'cost_diff_percent'

Order by cost difference percentage descending.
Hint: Use CASE statements and GROUP BY with HAVING.""",
                "schema_file": "hospital.sql",
                "expected_sql": """SELECT pn.province_name, AVG(CASE WHEN p.allergies IS NOT NULL THEN a.admission_cost END) AS avg_cost_with_allergies, AVG(CASE WHEN p.allergies IS NULL THEN a.admission_cost END) AS avg_cost_without_allergies, ROUND(((AVG(CASE WHEN p.allergies IS NOT NULL THEN a.admission_cost END) - AVG(CASE WHEN p.allergies IS NULL THEN a.admission_cost END)) / AVG(CASE WHEN p.allergies IS NULL THEN a.admission_cost END)) * 100, 2) AS cost_diff_percent
FROM patients p
JOIN admissions a ON p.patient_id = a.patient_id
JOIN province_names pn ON p.province_id = pn.province_id
GROUP BY pn.province_name
HAVING AVG(CASE WHEN p.allergies IS NOT NULL THEN a.admission_cost END) > AVG(CASE WHEN p.allergies IS NULL THEN a.admission_cost END) * 1.15
ORDER BY cost_diff_percent DESC;""",
                "topic": "Cost Analysis"
            },
            {
                "id": 204,
                "title": "Same-Day Readmission Risk",
                "difficulty": "Hard",
                "description": """Identify patients readmitted within 7 days with the same diagnosis.

Find patients who were readmitted within 7 days of discharge with the same diagnosis. Show:
- Patient name aliased as 'patient_name'
- Diagnosis
- First admission date aliased as 'first_admission'
- Second admission date aliased as 'second_admission'
- Days between admissions aliased as 'days_between'
- Total cost for both admissions aliased as 'total_cost'

Order by days between admissions.
Hint: Self-join admissions table with date and diagnosis matching.""",
                "schema_file": "hospital.sql",
                "expected_sql": """SELECT p.first_name || ' ' || p.last_name AS patient_name, a1.diagnosis, a1.admission_date AS first_admission, a2.admission_date AS second_admission, JULIANDAY(a2.admission_date) - JULIANDAY(a1.discharge_date) AS days_between, a1.admission_cost + a2.admission_cost AS total_cost
FROM patients p
JOIN admissions a1 ON p.patient_id = a1.patient_id
JOIN admissions a2 ON p.patient_id = a2.patient_id AND a1.diagnosis = a2.diagnosis AND a1.admission_id < a2.admission_id AND JULIANDAY(a2.admission_date) - JULIANDAY(a1.discharge_date) <= 7
ORDER BY days_between;""",
                "topic": "Readmission Analysis"
            },
            {
                "id": 205,
                "title": "Specialist Referral Network",
                "difficulty": "Hard",
                "description": """Identify doctors who frequently collaborate on patient care.

Find pairs of doctors from DIFFERENT specialties who have treated at least 3 of the same patients. Show:
- First doctor name aliased as 'doctor1_name' and specialty aliased as 'doctor1_specialty'
- Second doctor name aliased as 'doctor2_name' and specialty aliased as 'doctor2_specialty'
- Number of shared patients aliased as 'shared_patients'
- Average combined cost per shared patient aliased as 'avg_combined_cost'

Order by shared patient count descending.
Hint: Self-join doctors through admissions, ensuring different specialties.""",
                "schema_file": "hospital.sql",
                "expected_sql": """SELECT d1.first_name || ' ' || d1.last_name AS doctor1_name, d1.specialty AS doctor1_specialty, d2.first_name || ' ' || d2.last_name AS doctor2_name, d2.specialty AS doctor2_specialty, COUNT(DISTINCT a1.patient_id) AS shared_patients, AVG(a1.admission_cost + a2.admission_cost) AS avg_combined_cost
FROM doctors d1
JOIN admissions a1 ON d1.doctor_id = a1.attending_doctor_id
JOIN admissions a2 ON a1.patient_id = a2.patient_id AND a1.admission_id != a2.admission_id
JOIN doctors d2 ON a2.attending_doctor_id = d2.doctor_id
WHERE d1.doctor_id < d2.doctor_id AND d1.specialty != d2.specialty
GROUP BY d1.doctor_id, d1.first_name, d1.last_name, d1.specialty, d2.doctor_id, d2.first_name, d2.last_name, d2.specialty
HAVING COUNT(DISTINCT a1.patient_id) >= 3
ORDER BY shared_patients DESC;""",
                "topic": "Collaboration Analysis"
            },
            {
                "id": 206,
                "title": "High-Cost Patient Cohort",
                "difficulty": "Hard",
                "description": """Identify the top 10% most expensive patients for targeted care management.

Find patients whose total admission costs are in the top 10 percentile. Show:
- Patient name aliased as 'patient_name' and birth date aliased as 'birth_date'
- Total number of admissions aliased as 'admission_count'
- Total admission cost aliased as 'total_cost'
- Average cost per admission aliased as 'avg_cost'
- Most recent admission date aliased as 'last_admission'

Order by total cost descending, limit to top 10% of patients.
Hint: Use subquery to calculate the 90th percentile threshold.""",
                "schema_file": "hospital.sql",
                "expected_sql": """WITH patient_costs AS (
    SELECT p.patient_id, p.first_name, p.last_name, p.birth_date, COUNT(a.admission_id) AS admission_count, SUM(a.admission_cost) AS total_cost, AVG(a.admission_cost) AS avg_cost, MAX(a.admission_date) AS last_admission
    FROM patients p
    JOIN admissions a ON p.patient_id = a.patient_id
    GROUP BY p.patient_id, p.first_name, p.last_name, p.birth_date
)
SELECT first_name || ' ' || last_name AS patient_name, birth_date, admission_count, total_cost, avg_cost, last_admission
FROM patient_costs
WHERE total_cost >= (SELECT total_cost FROM patient_costs ORDER BY total_cost DESC LIMIT 1 OFFSET (SELECT COUNT(*) FROM patient_costs) / 10)
ORDER BY total_cost DESC;""",
                "topic": "Cost Management"
            },
            {
                "id": 207,
                "title": "Gender-Based Specialty Distribution",
                "difficulty": "Hard",
                "description": """Analyze if certain specialties treat more of one gender.

For each specialty, calculate the percentage of male vs female patients. Show only specialties where one gender represents more than 60% of patients. Display:
- Specialty name
- Total patients treated aliased as 'total_patients'
- Male patient count aliased as 'male_count' and percentage aliased as 'male_percentage'
- Female patient count aliased as 'female_count' and percentage aliased as 'female_percentage'
- Dominant gender aliased as 'dominant_gender'

Order by total patients descending.
Hint: Use CASE statements for gender counting and percentage calculations.""",
                "schema_file": "hospital.sql",
                "expected_sql": """SELECT d.specialty, COUNT(DISTINCT a.patient_id) AS total_patients, SUM(CASE WHEN p.gender = 'M' THEN 1 ELSE 0 END) AS male_count, ROUND(SUM(CASE WHEN p.gender = 'M' THEN 1 ELSE 0 END) * 100.0 / COUNT(DISTINCT a.patient_id), 2) AS male_percentage, SUM(CASE WHEN p.gender = 'F' THEN 1 ELSE 0 END) AS female_count, ROUND(SUM(CASE WHEN p.gender = 'F' THEN 1 ELSE 0 END) * 100.0 / COUNT(DISTINCT a.patient_id), 2) AS female_percentage, CASE WHEN SUM(CASE WHEN p.gender = 'M' THEN 1 ELSE 0 END) > SUM(CASE WHEN p.gender = 'F' THEN 1 ELSE 0 END) THEN 'Male' ELSE 'Female' END AS dominant_gender
FROM doctors d
JOIN admissions a ON d.doctor_id = a.attending_doctor_id
JOIN patients p ON a.patient_id = p.patient_id
GROUP BY d.specialty
HAVING MAX(male_percentage, female_percentage) > 60
ORDER BY total_patients DESC;""",
                "topic": "Demographics"
            },
            {
                "id": 208,
                "title": "Age Group Healthcare Utilization",
                "difficulty": "Hard",
                "description": """Understand healthcare usage patterns across age groups.

Create age groups (0-18, 19-35, 36-50, 51-65, 66+) and for each group show:
- Age group aliased as 'age_group'
- Total patients in group aliased as 'total_patients'
- Average number of admissions per patient aliased as 'avg_admissions_per_patient'
- Average total cost per patient aliased as 'avg_cost_per_patient'
- Most common diagnosis aliased as 'most_common_diagnosis'

Order by age group.
Hint: Use CASE for age grouping and multiple aggregations.""",
                "schema_file": "hospital.sql",
                "expected_sql": """WITH age_groups AS (
    SELECT p.patient_id, CASE WHEN (JULIANDAY('now') - JULIANDAY(p.birth_date)) / 365 < 19 THEN '0-18' WHEN (JULIANDAY('now') - JULIANDAY(p.birth_date)) / 365 < 36 THEN '19-35' WHEN (JULIANDAY('now') - JULIANDAY(p.birth_date)) / 365 < 51 THEN '36-50' WHEN (JULIANDAY('now') - JULIANDAY(p.birth_date)) / 365 < 66 THEN '51-65' ELSE '66+' END AS age_group
    FROM patients p
)
SELECT ag.age_group, COUNT(DISTINCT ag.patient_id) AS total_patients, ROUND(AVG(admission_counts.admission_count), 2) AS avg_admissions_per_patient, ROUND(AVG(admission_costs.total_cost), 2) AS avg_cost_per_patient, diagnosis_counts.diagnosis AS most_common_diagnosis
FROM age_groups ag
LEFT JOIN (SELECT patient_id, COUNT(*) AS admission_count FROM admissions GROUP BY patient_id) admission_counts ON ag.patient_id = admission_counts.patient_id
LEFT JOIN (SELECT patient_id, SUM(admission_cost) AS total_cost FROM admissions GROUP BY patient_id) admission_costs ON ag.patient_id = admission_costs.patient_id
LEFT JOIN (SELECT a.patient_id, a.diagnosis, COUNT(*) AS diag_count FROM admissions a GROUP BY a.patient_id, a.diagnosis) diagnosis_counts ON ag.patient_id = diagnosis_counts.patient_id
GROUP BY ag.age_group
ORDER BY CASE ag.age_group WHEN '0-18' THEN 1 WHEN '19-35' THEN 2 WHEN '36-50' THEN 3 WHEN '51-65' THEN 4 ELSE 5 END;""",
                "topic": "Age Demographics"
            },
            {
                "id": 209,
                "title": "Cost Efficiency by Specialty",
                "difficulty": "Hard",
                "description": """Identify which medical specialties provide the most cost-efficient care.

Calculate cost per patient per day of admission for each specialty. Show:
- Specialty name
- Total patients treated aliased as 'total_patients'
- Average length of stay (admission to discharge) aliased as 'avg_length_of_stay'
- Average cost per day aliased as 'avg_cost_per_day'
- Efficiency rank (1 = most efficient) aliased as 'efficiency_rank'

Only include discharged admissions (where discharge_date is not NULL) and specialties with at least 10 patients.
Order by cost per day ascending.
Hint: Calculate days between admission and discharge, then divide cost by days.""",
                "schema_file": "hospital.sql",
                "expected_sql": """SELECT d.specialty, COUNT(DISTINCT a.patient_id) AS total_patients, ROUND(AVG(JULIANDAY(a.discharge_date) - JULIANDAY(a.admission_date)), 2) AS avg_length_of_stay, ROUND(AVG(a.admission_cost / NULLIF(JULIANDAY(a.discharge_date) - JULIANDAY(a.admission_date), 0)), 2) AS avg_cost_per_day, RANK() OVER (ORDER BY AVG(a.admission_cost / NULLIF(JULIANDAY(a.discharge_date) - JULIANDAY(a.admission_date), 0))) AS efficiency_rank
FROM doctors d
JOIN admissions a ON d.doctor_id = a.attending_doctor_id
WHERE a.discharge_date IS NOT NULL
GROUP BY d.specialty
HAVING COUNT(DISTINCT a.patient_id) >= 10
ORDER BY avg_cost_per_day;""",
                "topic": "Efficiency Analysis"
            },
            {
                "id": 210,
                "title": "Comprehensive Patient Journey",
                "difficulty": "Hard",
                "description": """Create a detailed patient care timeline for patients with complex medical histories.

For patients with 3 or more admissions, create a comprehensive view showing:
- Patient name aliased as 'patient_name' and age aliased as 'age'
- Total number of admissions aliased as 'total_admissions'
- All admission dates (chronological) aliased as 'admission_dates'
- All doctors seen (unique list) aliased as 'doctors_seen'
- All diagnoses (unique list) aliased as 'diagnoses'
- Cumulative total cost aliased as 'cumulative_cost'

Order by total admissions descending.
Hint: Use GROUP_CONCAT or string aggregation for lists, multiple joins.""",
                "schema_file": "hospital.sql",
                "expected_sql": """WITH patient_admissions AS (
    SELECT p.patient_id, p.first_name || ' ' || p.last_name AS patient_name, ROUND((JULIANDAY('now') - JULIANDAY(p.birth_date)) / 365) AS age, COUNT(a.admission_id) AS total_admissions, GROUP_CONCAT(DISTINCT a.admission_date ORDER BY a.admission_date) AS admission_dates, GROUP_CONCAT(DISTINCT d.last_name) AS doctors_seen, GROUP_CONCAT(DISTINCT a.diagnosis) AS diagnoses, SUM(a.admission_cost) AS cumulative_cost
    FROM patients p
    JOIN admissions a ON p.patient_id = a.patient_id
    JOIN doctors d ON a.attending_doctor_id = d.doctor_id
    GROUP BY p.patient_id, p.first_name, p.last_name, p.birth_date
    HAVING COUNT(a.admission_id) >= 3
)
SELECT patient_name, age, total_admissions, admission_dates, doctors_seen, diagnoses, cumulative_cost
FROM patient_admissions
ORDER BY total_admissions DESC;""",
                "topic": "Patient Journey"
            }
        ]
    },
    
    "super-70-pack": {
        "title": "Super 70 Pack",
        "description": "TCS, Infosys, Deloitte, Amazon SQL Interview Questions 2025",
        "icon": "fa-fire",
        "questions": [
            # --- 1. Basics & Filtering (10 Questions) - TCS/Infosys Entry Rounds ---
            {
                "id": 301,
                "title": "Select All Columns",
                "difficulty": "Easy",
                "company": "Infosys",
                "description": "Write a query to select all columns from the employees table.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 302,
                "title": "Filter by Salary",
                "difficulty": "Easy",
                "company": "Deloitte",
                "description": "Filter employees with salary greater than 50000.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees WHERE salary > 50000;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 303,
                "title": "Pattern Matching with LIKE",
                "difficulty": "Easy",
                "company": "TCS",
                "description": "Use LIKE to find employee names starting with 'A'.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees WHERE name LIKE 'A%';",
                "topic": "Basics & Filtering"
            },
            {
                "id": 304,
                "title": "Order By Salary",
                "difficulty": "Easy",
                "company": "Infosys",
                "description": "Explain ORDER BY with ASC/DESC. Sort employees by salary in descending order.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees ORDER BY salary DESC;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 305,
                "title": "Distinct Departments",
                "difficulty": "Easy",
                "company": "Deloitte",
                "description": "Returns unique department IDs only from the employees table.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT DISTINCT dept_id FROM employees;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 306,
                "title": "Top 5 Salaries",
                "difficulty": "Easy",
                "company": "TCS",
                "description": "Use LIMIT to get the top 5 highest salaries.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees ORDER BY salary DESC LIMIT 5;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 307,
                "title": "Date Range with BETWEEN",
                "difficulty": "Easy",
                "company": "TCS",
                "description": "Use BETWEEN to find orders placed in the year 2025.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM orders WHERE order_date BETWEEN '2025-01-01' AND '2025-12-31';",
                "topic": "Basics & Filtering"
            },
            
            # --- 2. Aggregation (10 Questions) - TCS BFSI Heavy ---
            {
                "id": 308,
                "title": "Count Total Employees",
                "difficulty": "Easy",
                "company": "TCS",
                "description": "Count the total number of employees in the employees table.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT COUNT(*) FROM employees;",
                "topic": "Aggregation"
            },
            {
                "id": 309,
                "title": "Average Salary per Department",
                "difficulty": "Medium",
                "company": "Infosys",
                "description": "Calculate the average salary for each department.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT dept_id, AVG(salary) FROM employees GROUP BY dept_id;",
                "topic": "Aggregation"
            },
            {
                "id": 310,
                "title": "Max Salary Overall",
                "difficulty": "Easy",
                "company": "Deloitte",
                "description": "Find the maximum salary across all employees.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT MAX(salary) FROM employees;",
                "topic": "Aggregation"
            },
            {
                "id": 311,
                "title": "Employees with Salary > Dept Average",
                "difficulty": "Medium",
                "company": "TCS",
                "description": "Find employees whose salary is greater than their department's average salary.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees e WHERE salary > (SELECT AVG(salary) FROM employees WHERE dept_id = e.dept_id);",
                "topic": "Aggregation"
            },
            {
                "id": 312,
                "title": "Departments with >2 Employees",
                "difficulty": "Medium",
                "company": "Infosys",
                "description": "Use HAVING clause to find departments with more than 2 employees.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT dept_id, COUNT(*) FROM employees GROUP BY dept_id HAVING COUNT(*) > 2;",
                "topic": "Aggregation"
            },
            {
                "id": 313,
                "title": "Sum of Sales by Year",
                "difficulty": "Medium",
                "company": "Deloitte",
                "description": "Calculate the total sales amount grouped by year from the orders table.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT strftime('%Y', order_date) AS year, SUM(amount) FROM orders GROUP BY strftime('%Y', order_date);",
                "topic": "Aggregation"
            },
            {
                "id": 314,
                "title": "Min and Max in One Query",
                "difficulty": "Easy",
                "company": "TCS",
                "description": "Find both the minimum and maximum salary in a single query.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT MIN(salary), MAX(salary) FROM employees;",
                "topic": "Aggregation"
            },
            {
                "id": 315,
                "title": "Count Distinct Departments",
                "difficulty": "Easy",
                "company": "Infosys",
                "description": "Count the number of distinct departments that have employees.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT COUNT(DISTINCT dept_id) FROM employees;",
                "topic": "Aggregation"
            },
            {
                "id": 316,
                "title": "Total Salary by Department (Sorted)",
                "difficulty": "Medium",
                "company": "Deloitte",
                "description": "Calculate total salary by department and sort by total salary in descending order.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT dept_id, SUM(salary) FROM employees GROUP BY dept_id ORDER BY SUM(salary) DESC;",
                "topic": "Aggregation"
            },
            {
                "id": 317,
                "title": "Department Salary Subtotals and Grand Total",
                "difficulty": "Hard",
                "company": "TCS",
                "description": "Calculate department-wise salary totals along with a grand total row using UNION ALL (since SQLite does not support GROUP BY ROLLUP).",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT dept_id, SUM(salary) FROM employees GROUP BY dept_id UNION ALL SELECT NULL, SUM(salary) FROM employees;",
                "topic": "Aggregation"
            },
            
            # --- 3. Joins (14 Questions) - Infosys SP Favorites ---
            {
                "id": 318,
                "title": "INNER JOIN Employees and Departments",
                "difficulty": "Medium",
                "company": "Infosys",
                "description": "Use INNER JOIN to combine employees and departments tables.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name, d.dept_name FROM employees e INNER JOIN departments d ON e.dept_id = d.id;",
                "topic": "Joins"
            },
            {
                "id": 319,
                "title": "LEFT JOIN to Include All Employees",
                "difficulty": "Medium",
                "company": "TCS",
                "description": "Use LEFT JOIN to include all employees, even those without a department.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name, d.dept_name FROM employees e LEFT JOIN departments d ON e.dept_id = d.id;",
                "topic": "Joins"
            },
            {
                "id": 320,
                "title": "RIGHT JOIN (Simulate with LEFT)",
                "difficulty": "Medium",
                "company": "Deloitte",
                "description": "Simulate RIGHT JOIN using LEFT JOIN to show all departments.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT d.dept_name, e.name FROM departments d LEFT JOIN employees e ON d.id = e.dept_id;",
                "topic": "Joins"
            },
            {
                "id": 321,
                "title": "FULL OUTER JOIN Employees and Departments",
                "difficulty": "Hard",
                "company": "Infosys",
                "description": "Use FULL OUTER JOIN to return all employees and all departments, including unmatched rows from both tables.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name, d.dept_name FROM employees e FULL OUTER JOIN departments d ON e.dept_id = d.id;",
                "topic": "Joins"
            },
            {
                "id": 322,
                "title": "Self JOIN for Employee-Manager Hierarchy",
                "difficulty": "Medium",
                "company": "TCS",
                "description": "Use self JOIN to show employee-manager relationships.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name AS employee, m.name AS manager FROM employees e LEFT JOIN employees m ON e.manager_id = m.id;",
                "topic": "Joins"
            },
            {
                "id": 323,
                "title": "Multiple JOINs (3 Tables)",
                "difficulty": "Medium",
                "company": "Deloitte",
                "description": "Join three tables: employees, departments, and locations.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name, d.dept_name, l.city FROM employees e JOIN departments d ON e.dept_id = d.id JOIN locations l ON d.loc_id = l.id;",
                "topic": "Joins"
            },
            {
                "id": 324,
                "title": "CROSS JOIN for Cartesian Product",
                "difficulty": "Easy",
                "company": "Infosys",
                "description": "Use CROSS JOIN to create a Cartesian product of two tables.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name, d.dept_name FROM employees e CROSS JOIN departments d;",
                "topic": "Joins"
            },
            {
                "id": 325,
                "title": "Employees Earning More Than Manager",
                "difficulty": "Medium",
                "company": "TCS",
                "description": "Use self JOIN to find employees earning more than their manager.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name FROM employees e JOIN employees m ON e.manager_id = m.id WHERE e.salary > m.salary;",
                "topic": "Joins"
            },
            {
                "id": 326,
                "title": "Find Departments Without Employees",
                "difficulty": "Medium",
                "company": "Deloitte",
                "description": "Use LEFT JOIN to find departments that have no employees (where employee id is NULL).",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT d.dept_name FROM departments d LEFT JOIN employees e ON d.id = e.dept_id WHERE e.id IS NULL;",
                "topic": "Joins"
            },
            {
                "id": 327,
                "title": "UNION vs UNION ALL",
                "difficulty": "Easy",
                "company": "Infosys",
                "description": "Combine results from two queries using UNION.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT name FROM employees UNION SELECT name FROM contractors;",
                "topic": "Joins"
            },
            {
                "id": 328,
                "title": "INTERSECT Common Employees",
                "difficulty": "Medium",
                "company": "TCS",
                "description": "Find employees common to two departments using INTERSECT.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT name FROM employees WHERE dept_id = 1 INTERSECT SELECT name FROM employees WHERE dept_id = 2;",
                "topic": "Joins"
            },
            {
                "id": 329,
                "title": "3-Way JOIN with Aggregate",
                "difficulty": "Medium",
                "company": "Deloitte",
                "description": "Join departments and employees, then count employees per department.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT d.dept_name, COUNT(e.id) FROM departments d LEFT JOIN employees e ON d.id = e.dept_id GROUP BY d.dept_name;",
                "topic": "Joins"
            },
            {
                "id": 330,
                "title": "Self JOIN for Duplicates",
                "difficulty": "Hard",
                "company": "TCS",
                "description": "Use self JOIN to find duplicate employee names.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT DISTINCT e1.name FROM employees e1 JOIN employees e2 ON e1.name = e2.name AND e1.id != e2.id;",
                "topic": "Joins"
            },
            {
                "id": 331,
                "title": "JOIN with Subquery",
                "difficulty": "Hard",
                "company": "Deloitte",
                "description": "Join employees with a subquery to find those earning above department average.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT * FROM employees e JOIN (SELECT dept_id, AVG(salary) avg_sal FROM employees GROUP BY dept_id) d ON e.dept_id = d.dept_id WHERE e.salary > d.avg_sal;",
                "topic": "Joins"
            },
        {
            "id": 332,
            "title": "2nd Highest Salary",
            "difficulty": "Medium",
            "company": "Infosys",
            "description": "Find the second highest salary from the employees table using a subquery.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees);",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 333,
            "title": "Employees Above Overall Average",
            "difficulty": "Medium",
            "company": "TCS",
            "description": "Select all employees whose salary is above the overall average salary.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT * FROM employees WHERE salary > (SELECT AVG(salary) FROM employees);",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 334,
            "title": "Correlated Subquery for Dept Max",
            "difficulty": "Hard",
            "company": "Deloitte",
            "description": "Find all employees whose salary equals the maximum salary in their department using a correlated subquery.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT * FROM employees e WHERE salary = (SELECT MAX(salary) FROM employees WHERE dept_id = e.dept_id);",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 335,
            "title": "EXISTS for Departments with Employees",
            "difficulty": "Medium",
            "company": "Infosys",
            "description": "Find all departments that have at least one employee using EXISTS. Return all columns from the departments table (dept_id, dept_name, location_id).",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT * FROM departments d WHERE EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.dept_id);",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 336,
            "title": "Simple CTE for Recursive Hierarchy",
            "difficulty": "Hard",
            "company": "TCS",
            "description": "Use a recursive CTE to display the employee hierarchy starting from top-level managers (where manager_id IS NULL).",
            "schema_file": "employees.sql",
            "expected_sql": "WITH RECURSIVE hierarchy AS (SELECT emp_id, name, manager_id FROM employees WHERE manager_id IS NULL UNION ALL SELECT e.emp_id, e.name, e.manager_id FROM employees e JOIN hierarchy h ON e.manager_id = h.emp_id) SELECT * FROM hierarchy;",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 337,
            "title": "IN Subquery for Multiple Departments",
            "difficulty": "Medium",
            "company": "Deloitte",
            "description": "Find all employees who work in departments located in 'Ahmedabad' or 'Danapur' using IN with a subquery.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT * FROM employees WHERE dept_id IN (SELECT d.dept_id FROM departments d JOIN locations l ON d.location_id = l.location_id WHERE l.city IN ('Ahmedabad', 'Danapur'));",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 338,
            "title": "ALL/ANY Salary Comparison",
            "difficulty": "Hard",
            "company": "Infosys",
            "description": "Find employees whose salary is greater than ALL salaries in the 'Sales' department.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT * FROM employees WHERE salary > (SELECT MAX(salary) FROM employees WHERE dept_id = (SELECT dept_id FROM departments WHERE dept_name = 'Sales'));",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 339,
            "title": "Derived Table (Subquery in FROM)",
            "difficulty": "Medium",
            "company": "TCS",
            "description": "Use a derived table to find the average salary per department, then filter for departments with avg salary > 50000.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT dept_id, avg_salary FROM (SELECT dept_id, AVG(salary) AS avg_salary FROM employees GROUP BY dept_id) AS dept_avg WHERE avg_salary > 50000;",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 340,
            "title": "Non-Correlated Subquery Count",
            "difficulty": "Easy",
            "company": "Deloitte",
            "description": "Count the total number of employees using a subquery in the SELECT clause. Alias the result as 'total_employees'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT (SELECT COUNT(*) FROM employees) AS total_employees;",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 341,
            "title": "CTE for Median Salary",
            "difficulty": "Hard",
            "company": "Infosys",
            "description": "Use a CTE with window functions to calculate the median salary across all employees. Alias the output column as 'median_salary'.",
            "schema_file": "employees.sql",
            "expected_sql": "WITH ranked_salaries AS (SELECT salary, ROW_NUMBER() OVER (ORDER BY salary) AS rn, COUNT(*) OVER() AS total_count FROM employees) SELECT AVG(salary) AS median_salary FROM ranked_salaries WHERE rn IN ((total_count + 1) / 2, (total_count + 2) / 2);",
            "topic": "Subqueries & CTEs"
        },
        {
            "id": 342,
            "title": "ROW_NUMBER() Ranking Employees",
            "difficulty": "Medium",
            "company": "TCS",
            "description": "Rank employees by salary descending using ROW_NUMBER(). Show name, salary, and the row number aliased as 'rn'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT name, salary, ROW_NUMBER() OVER (ORDER BY salary DESC) AS rn FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 343,
            "title": "RANK vs DENSE_RANK for Ties",
            "difficulty": "Medium",
            "company": "Infosys",
            "description": "Show rank and dense rank of employees by salary to illustrate tie handling. Show name, salary, RANK() aliased as 'rnk', and DENSE_RANK() aliased as 'drnk'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT name, salary, RANK() OVER (ORDER BY salary DESC) AS rnk, DENSE_RANK() OVER (ORDER BY salary DESC) AS drnk FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 344,
            "title": "Running Total of Salaries by Dept",
            "difficulty": "Medium",
            "company": "Deloitte",
            "description": "Calculate a running total of salaries within each department ordered by employee id. Show emp_id, name, salary, and the running total aliased as 'running_total'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT emp_id, name, salary, SUM(salary) OVER (PARTITION BY dept_id ORDER BY emp_id) AS running_total FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 345,
            "title": "LAG() Previous Salary",
            "difficulty": "Hard",
            "company": "TCS",
            "description": "Show each employee's previous salary using LAG(). Show emp_id, name, salary, and the previous salary aliased as 'prev_salary'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT emp_id, name, salary, LAG(salary) OVER (ORDER BY emp_id) AS prev_salary FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 346,
            "title": "NTILE Quartiles",
            "difficulty": "Hard",
            "company": "Deloitte",
            "description": "Divide employees into four salary quartiles using NTILE(4). Show emp_id, name, salary, and the quartile number aliased as 'quartile'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT emp_id, name, salary, NTILE(4) OVER (ORDER BY salary) AS quartile FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 347,
            "title": "FIRST_VALUE() Department Head",
            "difficulty": "Hard",
            "company": "Deloitte",
            "description": "Show the highest-paid employee name per department using FIRST_VALUE(). Show dept_id and the employee name aliased as 'top_earner'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT dept_id, FIRST_VALUE(name) OVER (PARTITION BY dept_id ORDER BY salary DESC) AS top_earner FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 348,
            "title": "Percentile Rank of Salaries",
            "difficulty": "Hard",
            "company": "TCS",
            "description": "Calculate the percentile rank of each employee's salary. Show emp_id, name, salary, and the percentile rank aliased as 'pct'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT emp_id, name, salary, PERCENT_RANK() OVER (ORDER BY salary) AS pct FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 349,
            "title": "Moving Average Salary (Window Frame)",
            "difficulty": "Hard",
            "company": "Infosys",
            "description": "Calculate a 3-row moving average of salary (current row and two preceding rows). Show emp_id, name, salary, and the moving average aliased as 'moving_avg'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT emp_id, name, salary, AVG(salary) OVER (ORDER BY emp_id ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_avg FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 350,
            "title": "LEAD() Next Year's Salary",
            "difficulty": "Medium",
            "company": "Deloitte",
            "description": "Show each employee's next salary (if any) using LEAD(). Show emp_id, name, salary, and the next salary aliased as 'next_salary'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT emp_id, name, salary, LEAD(salary) OVER (ORDER BY emp_id) AS next_salary FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 351,
            "title": "CUME_DIST() Cumulative Distribution",
            "difficulty": "Hard",
            "company": "TCS",
            "description": "Calculate the cumulative distribution of salaries. Show emp_id, name, salary, and the cumulative distribution aliased as 'cum_dist'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT emp_id, name, salary, CUME_DIST() OVER (ORDER BY salary) AS cum_dist FROM employees;",
            "topic": "Window Functions"
        },
        {
            "id": 352,
            "title": "PIVOT Salaries by Department",
            "difficulty": "Hard",
            "company": "Deloitte",
            "description": "Pivot employee salaries to show each department as a column (using CASE aggregation as SQLite lacks PIVOT). Show dept_id and columns aliased 'Engineering' (dept_id 10), 'HR' (dept_id 20), and 'Sales' (dept_id 30).",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT dept_id,\n   MAX(CASE WHEN dept_id = 10 THEN salary END) AS Engineering,\n   MAX(CASE WHEN dept_id = 20 THEN salary END) AS HR,\n   MAX(CASE WHEN dept_id = 30 THEN salary END) AS Sales\nFROM employees GROUP BY dept_id;",
            "topic": "Advanced & Tricky"
        },
        {
            "id": 353,
            "title": "Find Gaps in Employee IDs",
            "difficulty": "Hard",
            "company": "Infosys",
            "description": "Identify missing employee IDs in the sequence. Alias the next available employee ID as 'gap'.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT (SELECT MIN(emp_id) FROM employees e2 WHERE e2.emp_id > e1.emp_id + 1) AS gap FROM employees e1 WHERE EXISTS (SELECT 1 FROM employees e2 WHERE e2.emp_id > e1.emp_id + 1);",
            "topic": "Advanced & Tricky"
        },
        {
            "id": 354,
            "title": "JSON Extract in Query",
            "difficulty": "Hard",
            "company": "Infosys",
            "description": "Extract a JSON field from a JSON column named data.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT json_extract(data, '$.name') FROM employees;",
            "topic": "Advanced & Tricky"
        },
        {
            "id": 355,
            "title": "String Split and Aggregate",
            "difficulty": "Medium",
            "company": "Deloitte",
            "description": "Split email addresses on '@' and aggregate domain names.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT name, SUBSTR(email, INSTR(email, '@') + 1) AS domain FROM employees;",
            "topic": "Advanced & Tricky"
        },
        {
            "id": 356,
            "title": "Find Islands (Consecutive Dates)",
            "difficulty": "Hard",
            "company": "Infosys",
            "description": "Identify consecutive date ranges (islands) of admission dates in the admissions table. Show the start date aliased as 'island_start', end date aliased as 'island_end', and day count aliased as 'days_in_island', ordered by 'island_start'.",
            "schema_file": "hospital.sql",
            "expected_sql": "WITH distinct_dates AS (SELECT DISTINCT admission_date FROM admissions), grp AS (SELECT admission_date, DATE(admission_date, '-' || ROW_NUMBER() OVER (ORDER BY admission_date) || ' days') AS grp_key FROM distinct_dates) SELECT MIN(admission_date) AS island_start, MAX(admission_date) AS island_end, COUNT(*) AS days_in_island FROM grp GROUP BY grp_key ORDER BY island_start;",
            "topic": "Advanced & Tricky"
        },
        {
            "id": 357,
            "title": "Find Missing Dates in Orders",
            "difficulty": "Hard",
            "company": "TCS",
            "description": "Generate every date across the full range of order dates and find which date(s) have no orders at all. Alias the date column as 'missing_date'.",
            "schema_file": "employees.sql",
            "expected_sql": "WITH RECURSIVE date_range(d) AS (SELECT MIN(order_date) FROM orders UNION ALL SELECT DATE(d, '+1 day') FROM date_range WHERE d < (SELECT MAX(order_date) FROM orders)) SELECT d AS missing_date FROM date_range WHERE d NOT IN (SELECT DISTINCT order_date FROM orders);",
            "topic": "Real-World Scenarios"
        },
        {
            "id": 358,
            "title": "Consecutive Order-Day Streaks (per Employee)",
            "difficulty": "Hard",
            "company": "Deloitte",
            "description": "Calculate each employee's longest streak of consecutive calendar days with at least one order, keeping only employees whose longest streak is 2 or more days. Show emp_id and the longest streak aliased as 'longest_streak', ordered by 'longest_streak' descending then emp_id.",
            "schema_file": "employees.sql",
            "expected_sql": "WITH grp AS (SELECT emp_id, order_date, DATE(order_date, '-' || ROW_NUMBER() OVER (PARTITION BY emp_id ORDER BY order_date) || ' days') AS grp_key FROM orders), streaks AS (SELECT emp_id, COUNT(*) AS streak_length FROM grp GROUP BY emp_id, grp_key) SELECT emp_id, MAX(streak_length) AS longest_streak FROM streaks GROUP BY emp_id HAVING MAX(streak_length) >= 2 ORDER BY longest_streak DESC, emp_id;",
            "topic": "Real-World Scenarios"
        },
        {
            "id": 359,
            "title": "Top 3 Highest-Value Orders per Category",
            "difficulty": "Medium",
            "company": "Infosys",
            "description": "Show the top three highest-value orders within each product category.",
            "schema_file": "employees.sql",
            "expected_sql": "SELECT order_id, product_category, amount FROM (SELECT order_id, product_category, amount, ROW_NUMBER() OVER (PARTITION BY product_category ORDER BY amount DESC) AS rn FROM orders) sub WHERE rn <= 3 ORDER BY product_category, amount DESC;",
            "topic": "Real-World Scenarios"
        }
        ]

    },
    "data-analyst-toolkit": {
        "title": "Data Analyst Toolkit",
        "description": "Master 10 KPIs & Metrics: Growth, Retention, Cohort Analysis & More.",
        "icon": "fa-chart-line",
        "questions": [
             {
                "id": 401,
                "title": "Monthly Sales Growth (MoM)",
                "difficulty": "Medium",
                "company": "Startup",
                "description": "Calculate the total sales for each month and the percentage growth compared to the previous month. Show month, total sales aliased as 'total_sales', and growth percentage aliased as 'mom_growth'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH monthly_sales AS (SELECT strftime('%Y-%m', order_date) AS month, SUM(amount) AS total_sales FROM orders GROUP BY month) SELECT month, total_sales, (total_sales - LAG(total_sales) OVER (ORDER BY month)) * 100.0 / LAG(total_sales) OVER (ORDER BY month) AS mom_growth FROM monthly_sales;",
                "topic": "Growth Metrics"
            },
            {
                "id": 402,
                "title": "7-Day Moving Average of Sales",
                "difficulty": "Hard",
                "company": "FinTech",
                "description": "Calculate the 7-day moving average of daily sales to smooth out volatility. Show order_date, daily sales aliased as 'daily_sales', and the 7-day moving average aliased as 'moving_avg_7d'.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT order_date, SUM(amount) AS daily_sales, AVG(SUM(amount)) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS moving_avg_7d FROM orders GROUP BY order_date;",
                "topic": "Time Series Analysis"
            },
            {
                "id": 403,
                "title": "Customer Retention (Repeat Buyers)",
                "difficulty": "Medium",
                "company": "E-Commerce",
                "description": "Identify customers who have placed more than one order. Show customer_name and the order count aliased as 'total_orders', ordered by 'total_orders' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT customer_name, COUNT(order_id) AS total_orders FROM orders GROUP BY customer_name HAVING COUNT(order_id) > 1 ORDER BY total_orders DESC;",
                "topic": "Retention & Churn"
            },
            {
                "id": 404,
                "title": "Top 3 Product Categories by Revenue",
                "difficulty": "Easy",
                "company": "Retail",
                "description": "Find the top 3 product categories generating the most revenue. Show product_category and total revenue aliased as 'total_revenue', ordered by 'total_revenue' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT product_category, SUM(amount) AS total_revenue FROM orders GROUP BY product_category ORDER BY total_revenue DESC LIMIT 3;",
                "topic": "Business Intelligence"
            },
            {
                "id": 405,
                "title": "Pareto Principle (80/20 Rule)",
                "difficulty": "Hard",
                "company": "Consulting",
                "description": "Calculate the cumulative percentage of revenue contributed by product categories to see which top categories drive 80% of sales. Show product_category, revenue, and cumulative percentage aliased as 'cumulative_pct'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH cat_sales AS (SELECT product_category, SUM(amount) AS revenue FROM orders GROUP BY product_category), total_sales AS (SELECT SUM(revenue) as global_total FROM cat_sales) SELECT product_category, revenue, SUM(revenue) OVER (ORDER BY revenue DESC) * 100.0 / (SELECT global_total FROM total_sales) AS cumulative_pct FROM cat_sales;",
                "topic": "Advanced Analytics"
            },
            {
                "id": 406,
                "title": "Orders by Day of Week",
                "difficulty": "Easy",
                "company": "Logistics",
                "description": "Analyze which day of the week gets the most orders (0=Sunday, 6=Saturday in SQLite strftime %w). Show the day number aliased as 'day_of_week' and order count aliased as 'order_count', ordered by 'order_count' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT strftime('%w', order_date) AS day_of_week, COUNT(*) AS order_count FROM orders GROUP BY day_of_week ORDER BY order_count DESC;",
                "topic": "Business Intelligence"
            },
             {
                "id": 407,
                "title": "High-Value Customers (Top 10%)",
                "difficulty": "Hard",
                "company": "Marketing",
                "description": "Identify customers whose average order value is in the top 10% of all average order values. Show customer_name and average order value aliased as 'avg_spend'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH cust_avg AS (SELECT customer_name, AVG(amount) as avg_spend FROM orders GROUP BY customer_name) SELECT customer_name, avg_spend FROM (SELECT customer_name, avg_spend, NTILE(10) OVER (ORDER BY avg_spend DESC) as decile FROM cust_avg) WHERE decile = 1;",
                "topic": "Customer Segmentation"
            },
            {
                "id": 408,
                "title": "Year-Over-Year (YoY) Growth",
                "difficulty": "Medium",
                "company": "Finance",
                "description": "Compare total sales of the current year vs the previous year. Show year, total sales aliased as 'total', previous year's total sales aliased as 'prev_year_total', and year-over-year growth percentage aliased as 'yoy_growth'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH yearly_sales AS (SELECT strftime('%Y', order_date) AS year, SUM(amount) AS total FROM orders GROUP BY year) SELECT year, total, LAG(total) OVER (ORDER BY year) AS prev_year_total, (total - LAG(total) OVER (ORDER BY year)) * 100.0 / LAG(total) OVER (ORDER BY year) AS yoy_growth FROM yearly_sales;",
                "topic": "Growth Metrics"
            },
            {
                "id": 409,
                "title": "Employee Sales Contribution",
                "difficulty": "Medium",
                "company": "HR Analytics",
                "description": "Calculate the total sales processed by each employee and their percentage contribution to overall sales. Show employee name aliased as 'name', total sales aliased as 'emp_sales', and contribution percentage aliased as 'pct_contribution', ordered by 'emp_sales' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT e.name, SUM(o.amount) AS emp_sales, SUM(o.amount) * 100.0 / (SELECT SUM(amount) FROM orders) AS pct_contribution FROM employees e JOIN orders o ON e.emp_id = o.emp_id GROUP BY e.name ORDER BY emp_sales DESC;",
                "topic": "Performance Analysis"
            },
            {
                "id": 410,
                "title": "Churn Risk (No Orders > 6 Months)",
                "difficulty": "Hard",
                "company": "SaaS",
                "description": "Find customers who ordered previously but have NOT placed an order in the last 6 months (assuming 'today' is 2025-12-11). Show customer_name and their last order date aliased as 'last_order'.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT customer_name, MAX(order_date) as last_order FROM orders GROUP BY customer_name HAVING last_order < date('2025-12-11', '-6 months');",
                "topic": "Retention & Churn"
            },
            {
                "id": 411,
                "title": "Cohort Retention Analysis",
                "difficulty": "Hard",
                "company": "SaaS",
                "description": "For each customer, find their 'cohort month' (the calendar month of their first-ever order). Then, for each cohort, count how many distinct customers from that cohort placed at least one more order in a later month. Show the cohort month aliased as 'cohort_month', cohort size aliased as 'cohort_size', and retained customers aliased as 'retained_customers', ordered by 'cohort_month'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH first_order AS (SELECT customer_name, MIN(strftime('%Y-%m', order_date)) AS cohort_month FROM orders GROUP BY customer_name), repeat_customers AS (SELECT DISTINCT o.customer_name, f.cohort_month FROM orders o JOIN first_order f ON o.customer_name = f.customer_name WHERE strftime('%Y-%m', o.order_date) > f.cohort_month) SELECT f.cohort_month, COUNT(DISTINCT f.customer_name) AS cohort_size, COUNT(DISTINCT r.customer_name) AS retained_customers FROM first_order f LEFT JOIN repeat_customers r ON f.customer_name = r.customer_name AND f.cohort_month = r.cohort_month GROUP BY f.cohort_month ORDER BY f.cohort_month;",
                "topic": "Cohort Analysis"
            },
            {
                "id": 412,
                "title": "Department Headcount Growth",
                "difficulty": "Medium",
                "company": "HR Analytics",
                "description": "For each year, show how many employees were hired that year and the cumulative company headcount by the end of that year. Show hire year aliased as 'hire_year', new hires aliased as 'new_hires', and cumulative headcount aliased as 'cumulative_headcount', ordered by 'hire_year'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH yearly_hires AS (SELECT strftime('%Y', hire_date) AS hire_year, COUNT(*) AS new_hires FROM employees GROUP BY hire_year) SELECT hire_year, new_hires, SUM(new_hires) OVER (ORDER BY hire_year) AS cumulative_headcount FROM yearly_hires ORDER BY hire_year;",
                "topic": "Workforce Analytics"
            },
            {
                "id": 413,
                "title": "RFM Customer Segmentation",
                "difficulty": "Medium",
                "company": "E-Commerce",
                "description": "Calculate Recency (days since last order, relative to 2025-12-11), Frequency (total number of orders), and Monetary (total amount spent) for each customer. Show customer_name, recency aliased as 'recency_days', frequency aliased as 'frequency', and monetary aliased as 'monetary', ordered by 'monetary' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT customer_name, CAST(JULIANDAY('2025-12-11') - JULIANDAY(MAX(order_date)) AS INTEGER) AS recency_days, COUNT(*) AS frequency, SUM(amount) AS monetary FROM orders GROUP BY customer_name ORDER BY monetary DESC;",
                "topic": "Customer Segmentation"
            },
            {
                "id": 414,
                "title": "Customer Lifecycle Stage",
                "difficulty": "Medium",
                "company": "Retail",
                "description": "Classify each customer as 'New' (exactly 1 order), 'Repeat' (2+ orders with the most recent one within the last 6 months of 2025-12-11), or 'Lapsed' (2+ orders but none in the last 6 months). Show customer_name and the classification aliased as 'lifecycle_stage', ordered by customer_name.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT customer_name, CASE WHEN COUNT(*) = 1 THEN 'New' WHEN MAX(order_date) >= DATE('2025-12-11', '-6 months') THEN 'Repeat' ELSE 'Lapsed' END AS lifecycle_stage FROM orders GROUP BY customer_name ORDER BY customer_name;",
                "topic": "Retention & Churn"
            },
            {
                "id": 415,
                "title": "Employee Tenure Buckets",
                "difficulty": "Easy",
                "company": "HR Analytics",
                "description": "Bucket each employee's tenure (as of 2025-12-11) into '<1 year', '1-3 years', '3-5 years', or '5+ years', and count employees in each bucket. Show the bucket aliased as 'tenure_bucket' and count aliased as 'employee_count', ordered by 'employee_count' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH tenure AS (SELECT emp_id, (JULIANDAY('2025-12-11') - JULIANDAY(hire_date)) / 365.0 AS years_tenure FROM employees) SELECT CASE WHEN years_tenure < 1 THEN '<1 year' WHEN years_tenure < 3 THEN '1-3 years' WHEN years_tenure < 5 THEN '3-5 years' ELSE '5+ years' END AS tenure_bucket, COUNT(*) AS employee_count FROM tenure GROUP BY tenure_bucket ORDER BY employee_count DESC;",
                "topic": "Workforce Analytics"
            },
            {
                "id": 416,
                "title": "Manager Span of Control",
                "difficulty": "Easy",
                "company": "Consulting",
                "description": "For each manager (excluding rows where manager_id is NULL), count how many employees directly report to them. Only include managers with 3 or more direct reports. Show manager_id and the direct report count aliased as 'direct_reports', ordered by 'direct_reports' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT manager_id, COUNT(*) AS direct_reports FROM employees WHERE manager_id IS NOT NULL GROUP BY manager_id HAVING COUNT(*) >= 3 ORDER BY direct_reports DESC;",
                "topic": "Organizational Analytics"
            },
            {
                "id": 417,
                "title": "Salary Bands per Department",
                "difficulty": "Medium",
                "company": "Finance",
                "description": "For each department, count how many employees fall into each salary band: 'Under 75k', '75k-125k', '125k-175k', or 'Over 175k'. Show dept_id, the band aliased as 'salary_band', and count aliased as 'employee_count', ordered by dept_id and 'salary_band'.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT dept_id, CASE WHEN salary < 75000 THEN 'Under 75k' WHEN salary < 125000 THEN '75k-125k' WHEN salary < 175000 THEN '125k-175k' ELSE 'Over 175k' END AS salary_band, COUNT(*) AS employee_count FROM employees GROUP BY dept_id, salary_band ORDER BY dept_id, salary_band;",
                "topic": "Compensation Analytics"
            },
            {
                "id": 418,
                "title": "Reporting Chain Depth",
                "difficulty": "Hard",
                "company": "Startup",
                "description": "Using a recursive CTE, calculate how many levels below the top-level manager(s) (manager_id IS NULL) each employee sits, and count employees at each level. Show level and count aliased as 'employee_count', ordered by level.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH RECURSIVE hierarchy AS (SELECT emp_id, manager_id, 0 AS level FROM employees WHERE manager_id IS NULL UNION ALL SELECT e.emp_id, e.manager_id, h.level + 1 FROM employees e JOIN hierarchy h ON e.manager_id = h.emp_id) SELECT level, COUNT(*) AS employee_count FROM hierarchy GROUP BY level ORDER BY level;",
                "topic": "Organizational Analytics"
            },
            {
                "id": 419,
                "title": "Average Order Value by Quarter",
                "difficulty": "Medium",
                "company": "FinTech",
                "description": "Calculate the average order value (AOV) for each year-quarter combination. Show year aliased as 'year', quarter aliased as 'quarter', and average order value aliased as 'avg_order_value', ordered by year and quarter.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT strftime('%Y', order_date) AS year, ((CAST(strftime('%m', order_date) AS INTEGER) - 1) / 3) + 1 AS quarter, AVG(amount) AS avg_order_value FROM orders GROUP BY year, quarter ORDER BY year, quarter;",
                "topic": "Time Series Analysis"
            },
            {
                "id": 420,
                "title": "Top Customer per Product Category",
                "difficulty": "Medium",
                "company": "Marketing",
                "description": "Find the single highest-spending customer within each product category. Show product_category, customer_name, and total spent aliased as 'total_spent', ordered by product_category.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT product_category, customer_name, total_spent FROM (SELECT product_category, customer_name, SUM(amount) AS total_spent, ROW_NUMBER() OVER (PARTITION BY product_category ORDER BY SUM(amount) DESC) AS rn FROM orders GROUP BY product_category, customer_name) sub WHERE rn = 1 ORDER BY product_category;",
                "topic": "Customer Segmentation"
            },
            {
                "id": 421,
                "title": "Department Salary Variance vs Company Average",
                "difficulty": "Medium",
                "company": "HR Analytics",
                "description": "For each department, show its average salary and how much higher or lower it is than the company-wide average salary. Show dept_id, department average salary aliased as 'dept_avg_salary', and difference from company average aliased as 'variance_from_company_avg', ordered by 'variance_from_company_avg' descending.",
                "schema_file": "employees.sql",
                "expected_sql": "SELECT dept_id, AVG(salary) AS dept_avg_salary, AVG(salary) - (SELECT AVG(salary) FROM employees) AS variance_from_company_avg FROM employees GROUP BY dept_id ORDER BY variance_from_company_avg DESC;",
                "topic": "Compensation Analytics"
            },
            {
                "id": 422,
                "title": "Average Days Between Orders per Customer",
                "difficulty": "Hard",
                "company": "E-Commerce",
                "description": "For customers with at least 2 orders, calculate the average number of days between their consecutive orders. Show customer_name and average days aliased as 'avg_days_between_orders', ordered by 'avg_days_between_orders'.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH ordered AS (SELECT customer_name, order_date, LAG(order_date) OVER (PARTITION BY customer_name ORDER BY order_date) AS prev_order_date FROM orders) SELECT customer_name, AVG(JULIANDAY(order_date) - JULIANDAY(prev_order_date)) AS avg_days_between_orders FROM ordered WHERE prev_order_date IS NOT NULL GROUP BY customer_name ORDER BY avg_days_between_orders;",
                "topic": "Advanced Analytics"
            },
            {
                "id": 423,
                "title": "New vs Returning Customer Revenue Split",
                "difficulty": "Hard",
                "company": "Growth",
                "description": "For each month, split total revenue between 'New' customers (placing their first-ever order that month) and 'Returning' customers (who had ordered before). Show month, new customer revenue aliased as 'new_customer_revenue', and returning customer revenue aliased as 'returning_customer_revenue', ordered by month.",
                "schema_file": "employees.sql",
                "expected_sql": "WITH first_order AS (SELECT customer_name, MIN(strftime('%Y-%m', order_date)) AS first_month FROM orders GROUP BY customer_name) SELECT strftime('%Y-%m', o.order_date) AS month, SUM(CASE WHEN strftime('%Y-%m', o.order_date) = f.first_month THEN o.amount ELSE 0 END) AS new_customer_revenue, SUM(CASE WHEN strftime('%Y-%m', o.order_date) != f.first_month THEN o.amount ELSE 0 END) AS returning_customer_revenue FROM orders o JOIN first_order f ON o.customer_name = f.customer_name GROUP BY month ORDER BY month;",
                "topic": "Business Intelligence"
            }
        ]
    },

    "master-inner-join": {
        "title": "Master Inner Join",
        "description": "Master SQL Inner Joins with real-world hospital database scenarios. Practice Easy, Medium, and Hard join queries.",
        "icon": "fa-link",
        "schema_locked": True,
        "questions": [
            # EASY (3 questions)
            {
                "id": 24,
                "title": "Patient Province Names",
                "difficulty": "Easy",
                "description": "Show first_name, last_name, and province_name for all patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, p.last_name, n.province_name FROM patients p JOIN province_names n ON p.province_id = n.province_id;",
                "topic": "Easy"
            },
            {
                "id": 25,
                "title": "Admissions and Patients",
                "difficulty": "Easy",
                "description": "Show admission_id, admission_date, and the patient's first_name for every admission.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, a.admission_date, p.first_name FROM admissions a JOIN patients p ON a.patient_id = p.patient_id;",
                "topic": "Easy"
            },
            {
                "id": 26,
                "title": "Doctors and Admissions",
                "difficulty": "Easy",
                "description": "Show admission_id and the attending doctor's last_name.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, d.last_name FROM admissions a JOIN doctors d ON a.attending_doctor_id = d.doctor_id;",
                "topic": "Easy"
            },
            {
                "id": 411,
                "title": "Patient and Diagnosis",
                "difficulty": "Easy",
                "description": "Show first_name, last_name, and diagnosis for all admitted patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, p.last_name, a.diagnosis FROM patients p JOIN admissions a ON p.patient_id = a.patient_id;",
                "topic": "Easy"
            },
            {
                "id": 412,
                "title": "Doctor and Admission Date",
                "difficulty": "Easy",
                "description": "Show doctor's last_name and their scheduled admission_date.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, a.admission_date FROM doctors d JOIN admissions a ON d.doctor_id = a.attending_doctor_id;",
                "topic": "Easy"
            },

            # MEDIUM (3 questions)
            {
                "id": 27,
                "title": "Admissions for 'Cardiologist'",
                "difficulty": "Medium",
                "description": "Show admission_id, patient_id, and doctor's last_name for admissions attended by a 'Cardiologist'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, a.patient_id, d.last_name FROM admissions a JOIN doctors d ON a.attending_doctor_id = d.doctor_id WHERE d.specialty = 'Cardiologist';",
                "topic": "Medium"
            },
            {
                "id": 28,
                "title": "Ontario Patients Admissions",
                "difficulty": "Medium",
                "description": "Show admission_id, admission_date, and patient's city for patients from 'ON' (Ontario).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.admission_id, a.admission_date, p.city FROM admissions a JOIN patients p ON a.patient_id = p.patient_id WHERE p.province_id = 'ON';",
                "topic": "Medium"
            },
            {
                "id": 29,
                "title": "Full Admission Details",
                "difficulty": "Medium",
                "description": "Show patient first_name, diagnosis, and attending doctor's last_name for all admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, a.diagnosis, d.last_name FROM admissions a JOIN patients p ON a.patient_id = p.patient_id JOIN doctors d ON a.attending_doctor_id = d.doctor_id;",
                "topic": "Medium"
            },
            {
                "id": 413,
                "title": "Admissions by Province",
                "difficulty": "Medium",
                "description": "Count total admissions for each province name.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, COUNT(*) FROM admissions a JOIN patients p ON a.patient_id = p.patient_id JOIN province_names n ON p.province_id = n.province_id GROUP BY n.province_name;",
                "topic": "Medium"
            },
            {
                "id": 414,
                "title": "Patient Admission History",
                "difficulty": "Medium",
                "description": "Show patient first_name and their total number of admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, COUNT(a.admission_id) FROM patients p JOIN admissions a ON p.patient_id = a.patient_id GROUP BY p.first_name;",
                "topic": "Medium"
            },

            # HARD (3 questions)
            {
                "id": 30,
                "title": "Total Cost by Province",
                "difficulty": "Hard",
                "description": "Calculate the total admission_cost for all patients in each province. Show province_name and the total cost aliased as 'total_cost'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, SUM(a.admission_cost) as total_cost FROM admissions a JOIN patients p ON a.patient_id = p.patient_id JOIN province_names n ON p.province_id = n.province_id GROUP BY n.province_name;",
                "topic": "Hard"
            },
            {
                "id": 31,
                "title": "Expensive Admissions Details",
                "difficulty": "Hard",
                "description": "Show patient first_name, doctor last_name, and diagnosis for admissions costing more than 5000.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, d.last_name, a.diagnosis FROM admissions a JOIN patients p ON a.patient_id = p.patient_id JOIN doctors d ON a.attending_doctor_id = d.doctor_id WHERE a.admission_cost > 5000;",
                "topic": "Hard"
            },
            {
                "id": 32,
                "title": "Doctors with Ontario Patients",
                "difficulty": "Hard",
                "description": "List distinct first_name and last_name of doctors who have treated patients from 'Ontario'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT DISTINCT d.first_name, d.last_name FROM doctors d JOIN admissions a ON d.doctor_id = a.attending_doctor_id JOIN patients p ON a.patient_id = p.patient_id JOIN province_names n ON p.province_id = n.province_id WHERE n.province_name = 'Ontario';",
                "topic": "Hard"
            },
            {
                "id": 415,
                "title": "Avg Cost per Specialty",
                "difficulty": "Hard",
                "description": "Show average admission_cost for each doctor specialty, sorted by cost descending.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.specialty, AVG(a.admission_cost) FROM doctors d JOIN admissions a ON d.doctor_id = a.attending_doctor_id GROUP BY d.specialty ORDER BY AVG(a.admission_cost) DESC;",
                "topic": "Hard"
            },
            {
                "id": 416,
                "title": "Province Max Cost",
                "difficulty": "Hard",
                "description": "Show province_name and the highest admission_cost recorded in that province.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, MAX(a.admission_cost) FROM province_names n JOIN patients p ON n.province_id = p.province_id JOIN admissions a ON p.patient_id = a.patient_id GROUP BY n.province_name;",
                "topic": "Hard"
            }
        ]
    }
}

# Helper to get all questions for a specific set ID (or default)
def get_questions(set_id="practice"):
    return QUESTION_SETS.get(set_id, QUESTION_SETS["practice"])["questions"]

def get_question_set_info(set_id="practice"):
    data = QUESTION_SETS.get(set_id, QUESTION_SETS["practice"])
    return {
        "id": set_id,
        "title": data["title"],
        "description": data["description"],
        "icon": data.get("icon", "fa-database"),
        "schema_locked": data.get("schema_locked", False)
    }

# Temporary backward compatibility
QUESTIONS = QUESTION_SETS["practice"]["questions"]