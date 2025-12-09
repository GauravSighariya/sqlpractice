import random
from faker import Faker
from datetime import date, timedelta

fake = Faker('en_CA')  # Canadian locale for provinces/cities
Faker.seed(42)  # For reproducibility

# Configuration
NUM_PATIENTS = 1000
NUM_DOCTORS = 50
NUM_ADMISSIONS = 2000

PROVINCES = [
    ('ON', 'Ontario'),
    ('QC', 'Quebec'),
    ('BC', 'British Columbia'),
    ('AB', 'Alberta'),
    ('NS', 'Nova Scotia'),
    ('MB', 'Manitoba'),
    ('SK', 'Saskatchewan'),
    ('NB', 'New Brunswick'),
    ('PE', 'Prince Edward Island'),
    ('NL', 'Newfoundland and Labrador')
]

SPECIALTIES = [
    'Cardiologist', 'Neurologist', 'Pediatrician', 'Endocrinologist',
    'Diagnostician', 'Oncologist', 'Immunologist', 'Surgeon',
    'Psychiatrist', 'Dermatologist', 'Orthopedist', 'Gastroenterologist'
]

ALLERGIES = [
    'Peanuts', 'Penicillin', 'Dust', 'Pollen', 'Bees', 'Latex', 
    'Shellfish', 'Dairy', 'Soy', 'Eggs', 'Sulfa'
]

DIAGNOSES = [
    'Hypertension', 'Migraine', 'Flu', 'Heart Attack', 'Arrhythmia',
    'Pneumonia', 'Fractured Arm', 'Allergic Reaction', 'Heart Failure',
    'Diabetes', 'Appendicitis', 'Bronchitis', 'Concussion'
]

def generate_ddl():
    return """-- Hospital Schema Refactored (Generated)

DROP TABLE IF EXISTS admissions;
DROP TABLE IF EXISTS patients;
DROP TABLE IF EXISTS doctors;
DROP TABLE IF EXISTS province_names;

CREATE TABLE province_names (
    province_id CHAR(2) PRIMARY KEY,
    province_name VARCHAR(30)
);

CREATE TABLE patients (
    patient_id INTEGER PRIMARY KEY,
    first_name VARCHAR(30),
    last_name VARCHAR(30),
    gender CHAR(1),
    birth_date DATE,
    city VARCHAR(30),
    province_id CHAR(2),
    allergies VARCHAR(80),
    height DECIMAL(3,0),
    weight DECIMAL(4,0),
    FOREIGN KEY (province_id) REFERENCES province_names(province_id)
);

CREATE TABLE doctors (
    doctor_id INTEGER PRIMARY KEY,
    first_name VARCHAR(30),
    last_name VARCHAR(30),
    specialty VARCHAR(25)
);

CREATE TABLE admissions (
    admission_id INTEGER PRIMARY KEY,
    patient_id INT,
    admission_date DATE,
    discharge_date DATE,
    diagnosis VARCHAR(50),
    attending_doctor_id INT,
    admission_cost DECIMAL(10,2),
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (attending_doctor_id) REFERENCES doctors(doctor_id)
);
"""

def generate_provinces():
    lines = ["-- Provinces", "INSERT INTO province_names (province_id, province_name) VALUES"]
    values = []
    for pid, pname in PROVINCES:
        values.append(f"('{pid}', '{pname}')")
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

def generate_doctors():
    lines = ["-- Doctors", "INSERT INTO doctors (doctor_id, first_name, last_name, specialty) VALUES"]
    values = []
    for i in range(1, NUM_DOCTORS + 1):
        fname = fake.first_name().replace("'", "''")
        lname = fake.last_name().replace("'", "''")
        spec = random.choice(SPECIALTIES)
        values.append(f"({i}, '{fname}', '{lname}', '{spec}')")
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

def generate_patients():
    lines = ["-- Patients", "INSERT INTO patients (patient_id, first_name, last_name, gender, birth_date, city, province_id, allergies, height, weight) VALUES"]
    values = []
    for i in range(1, NUM_PATIENTS + 1):
        fname = fake.first_name().replace("'", "''")
        lname = fake.last_name().replace("'", "''")
        gender = random.choice(['M', 'F'])
        dob = fake.date_of_birth(minimum_age=0, maximum_age=90)
        city = fake.city().replace("'", "''")
        prov = random.choice(PROVINCES)[0]
        
        # 30% chance of allergy
        allergy = f"'{random.choice(ALLERGIES)}'" if random.random() < 0.3 else "NULL"
        
        height = random.randint(140, 200) if getattr(dob, 'year', 2000) < 2010 else random.randint(50, 160)
        weight = random.randint(50, 120) if getattr(dob, 'year', 2000) < 2010 else random.randint(3, 50)
        
        values.append(f"({i}, '{fname}', '{lname}', '{gender}', '{dob}', '{city}', '{prov}', {allergy}, {height}, {weight})")
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

def generate_admissions():
    lines = ["-- Admissions", "INSERT INTO admissions (admission_id, patient_id, admission_date, discharge_date, diagnosis, attending_doctor_id, admission_cost) VALUES"]
    values = []
    for i in range(1, NUM_ADMISSIONS + 1):
        pid = random.randint(1, NUM_PATIENTS)
        did = random.randint(1, NUM_DOCTORS)
        
        # Date logic
        adm_date = fake.date_between(start_date='-2y', end_date='today')
        stay_days = random.randint(1, 14)
        dis_date = adm_date + timedelta(days=stay_days)
        
        diagnosis = random.choice(DIAGNOSES)
        cost = round(random.uniform(500.0, 10000.0), 2)
        
        values.append(f"({i}, {pid}, '{adm_date}', '{dis_date}', '{diagnosis}', {did}, {cost})")
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

if __name__ == "__main__":
    content = [
        generate_ddl(),
        generate_provinces(),
        generate_doctors(),
        generate_patients(),
        generate_admissions()
    ]
    
    with open("schemas/hospital.sql", "w") as f:
        f.write("\n\n".join(content))
        
    print(f"Successfully generated hospital.sql with {NUM_PATIENTS} patients and {NUM_ADMISSIONS} admissions.")
