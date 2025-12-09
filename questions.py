# questions.py
from pathlib import Path

QUESTION_SETS = {
    "practice": {
        "title": "General Practice",
        "description": "Standard SQL questions for beginners.",
        "icon": "fa-layer-group",
        "questions": [
            # --- 1. Basics & Filtering ---
            {
                "id": 1,
                "title": "Select All Patients",
                "difficulty": "Easy",
                "description": "Retrieve all columns from the patients table.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients;",
                "topic": "Basics & Filtering"
            },
            {
                "id": 2,
                "title": "Filter by Province",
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
                "description": "Find patients born between 1980 and 1990 (inclusive).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE birth_date BETWEEN '1980-01-01' AND '1990-12-31';",
                "topic": "Basics & Filtering"
            },
            {
                "id": 7,
                "title": "Complex Filtering (IN)",
                "difficulty": "Easy",
                "description": "Find patients who live in 'Toronto' or 'Montreal'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE city IN ('Toronto', 'Montreal');",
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
                "description": "Show attending_doctor_id that have more than 1 admission (HAVING clause).",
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
                "description": "Calculate the total admission_cost for all patients in each province. Show province_name and total cost.",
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
                "description": "List all doctors and their admissions. Keep doctors with no admissions.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, a.admission_id FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id;",
                "topic": "Left Join"
            },
            {
                "id": 34,
                "title": "Provinces / Patients (Left)",
                "difficulty": "Easy",
                "description": "List all province names and the patients in them. Keep provinces with no patients.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, p.first_name FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id;",
                "topic": "Left Join"
            },
            {
                "id": 35,
                "title": "Patients No Admissions Only",
                "difficulty": "Easy",
                "description": "Find patients who have never been admitted (using LEFT JOIN ... IS NULL).",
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
                "description": "List all patients and their admissions. Keep patients with no admissions.",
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
                "description": "Show patient name and diagnosis. If valid, show diagnosis, else 'Healthy'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, COALESCE(a.diagnosis, 'Healthy') FROM patients p LEFT JOIN admissions a ON p.patient_id = a.patient_id;",
                "topic": "Left Join"
            },

            # --- 5. Right Join (Simulated) ---
            
            {
                "id": 42,
                "title": "Admissions / Patients (Right)",
                "difficulty": "Easy",
                "description": "List all patients and admission IDs (Simulate Right Join: Patients LEFT JOIN Admissions).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name, a.admission_id FROM patients p LEFT JOIN admissions a ON p.patient_id = a.patient_id;",
                "topic": "Right Join (Simulated)"
            },
             {
                "id": 43,
                "title": "Provinces / Patients (Right)",
                "difficulty": "Easy",
                "description": "Show all provinces and any patients (Province Left Join Patients).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, p.first_name FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 44,
                "title": "All Allergies",
                "difficulty": "Easy",
                "description": "Select distinct allergies from patients (Use Left Join to nothing... actually just distinct is fine but let's do Patients Left Join Admissions for context).",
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
                "description": "List all doctors and their admissions (Simulate Right Join using Left Join starting with doctors).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, a.admission_id FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 47,
                "title": "Province Patient Count",
                "difficulty": "Hard",
                "description": "Count patients per province (Simulate Right Join).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, COUNT(p.patient_id) FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id GROUP BY n.province_name;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 48,
                "title": "Avg Weight per Province",
                "difficulty": "Hard",
                "description": "Avg patient weight per province, including those with 0 patients (returns null).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT n.province_name, AVG(p.weight) FROM province_names n LEFT JOIN patients p ON n.province_id = p.province_id GROUP BY n.province_name;",
                "topic": "Right Join (Simulated)"
            },
            {
                "id": 49,
                "title": "Max Cost per Doc (All Docs)",
                "difficulty": "Hard",
                "description": "Max admission cost per doctor (include all doctors).",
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
                "description": "Find pairs of patients who live in the same city.",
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
                "title": "Small Cross (2x2)",
                "difficulty": "Easy",
                "description": "Cross join province_names with itself (just for demo).",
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
                "description": "Generate all possible pairings of patients and doctors (theoretical schedule).",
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
                "description": "Select patient first_name and the total count of their admissions as a column.",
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
                "description": "Rank patients by height (tallest to shortest) using ROW_NUMBER().",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT first_name, height, ROW_NUMBER() OVER(ORDER BY height DESC) as rnk FROM patients;",
                "topic": "Window Functions"
            },
            {
                "id": 81,
                "title": "Rank vs Dense Rank",
                "difficulty": "Medium",
                "description": "Rank patients by weight. Compare RANK() and DENSE_RANK().",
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
                "description": "Calculate the running total of admission costs ordered by admission_date.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT admission_date, admission_cost, SUM(admission_cost) OVER(ORDER BY admission_date) as running_total FROM admissions;",
                "topic": "Window Functions"
            },
            {
                "id": 84,
                "title": "Next Admission Date (LEAD)",
                "difficulty": "Hard",
                "description": "For each admission, show the date of the *next* admission for the same patient.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT patient_id, admission_date, LEAD(admission_date) OVER(PARTITION BY patient_id ORDER BY admission_date) as next_admission FROM admissions;",
                "topic": "Window Functions"
            },
            {
                "id": 85,
                "title": "Moving Average Cost",
                "difficulty": "Hard",
                "description": "Calculate a 3-period moving average of admission costs (current row and 2 preceding).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT admission_date, admission_cost, AVG(admission_cost) OVER(ORDER BY admission_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) as moving_avg FROM admissions;",
                "topic": "Window Functions"
            }
            
        ]
    },
    "super-70": {
        "title": "Super 70 SQL",
        "description": "70 Essential SQL questions to master hospital data.",
        "icon": "fa-bolt",
        "questions": [
            {
                "id": 101,
                "title": "Male patients with allergies",
                "difficulty": "Easy",
                "description": "Find patients who are male AND have allergies (not null).",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE gender = 'M' AND allergies IS NOT NULL;",
                "topic": "Filtering"
            },
            {
                "id": 102,
                "title": "Doctors with 'logist' in specialty",
                "difficulty": "Easy",
                "description": "Find doctors whose specialty ends with 'logist'.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM doctors WHERE specialty LIKE '%logist';",
                "topic": "Pattern Matching"
            },
            {
                "id": 103,
                "title": "Patients born in the 80s",
                "difficulty": "Medium",
                "description": "Find patients born between 1980-01-01 and 1989-12-31.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT * FROM patients WHERE birth_date BETWEEN '1980-01-01' AND '1989-12-31';",
                "topic": "Date Filtering"
            },
            {
                "id": 110,
                "title": "Admissions with doctor name",
                "difficulty": "Medium",
                "description": "Show admission diagnosis and the attending doctor's last name.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT a.diagnosis, d.last_name FROM admissions a JOIN doctors d ON a.attending_doctor_id = d.doctor_id;",
                "topic": "Joins"
            },
            {
                "id": 111,
                "title": "Patient and doctor names",
                "difficulty": "Easy",
                "description": "Show patient first name and doctor last name for all combinations.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT p.first_name AS patient_name, d.last_name AS doctor_name FROM patients p CROSS JOIN doctors d;",
                "topic": "Joins"
            },
            {
                "id": 120,
                "title": "Average height by province",
                "difficulty": "Medium",
                "description": "Find the average height of patients for each province name.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT pn.province_name, AVG(p.height) AS avg_height FROM patients p JOIN province_names pn ON p.province_id = pn.province_id GROUP BY pn.province_name;",
                "topic": "Joins & Aggregation"
            },
            {
                "id": 121,
                "title": "Total admissions per doctor",
                "difficulty": "Medium",
                "description": "Count the total number of admissions for each doctor.",
                "schema_file": "hospital.sql",
                "expected_sql": "SELECT d.last_name, COUNT(a.admission_id) AS total_admissions FROM doctors d LEFT JOIN admissions a ON d.doctor_id = a.attending_doctor_id GROUP BY d.last_name;",
                "topic": "Aggregates & Joins"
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
        "icon": data.get("icon", "fa-database")
    }

# Temporary backward compatibility
QUESTIONS = QUESTION_SETS["practice"]["questions"]