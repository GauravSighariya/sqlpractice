import random
from faker import Faker
from datetime import date, timedelta

fake = Faker('en_IN')  # Indian context as question sets mention TCS, Infosys
Faker.seed(42)

# Configuration
NUM_LOCATIONS = 50
NUM_DEPARTMENTS = 20
NUM_EMPLOYEES = 1000
NUM_ORDERS = 2000

def generate_ddl():
    return """-- schemas/employees.sql
-- Generated large dataset for SQL Practice

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS locations;

-- Locations
CREATE TABLE locations (
    location_id INTEGER PRIMARY KEY,
    city TEXT NOT NULL,
    state TEXT
);

-- Departments
CREATE TABLE departments (
    dept_id INTEGER PRIMARY KEY,
    dept_name TEXT NOT NULL,
    location_id INTEGER,
    FOREIGN KEY (location_id) REFERENCES locations(location_id)
);

-- Employees (with manager hierarchy)
CREATE TABLE employees (
    emp_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    salary INTEGER,
    dept_id INTEGER,
    manager_id INTEGER,           -- for self-join
    hire_date DATE,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id),
    FOREIGN KEY (manager_id) REFERENCES employees(emp_id)
);

-- Orders (linked to employees who processed them)
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_name TEXT,
    order_date DATE,
    amount INTEGER,
    product_category TEXT,
    emp_id INTEGER,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
);
"""

def generate_locations():
    lines = ["-- Locations", "INSERT INTO locations (location_id, city, state) VALUES"]
    values = []
    
    # Pre-defined major cities to ensure realism
    major_cities = [
        ('Bangalore', 'Karnataka'), ('Mumbai', 'Maharashtra'), ('Delhi', 'Delhi'),
        ('Hyderabad', 'Telangana'), ('Chennai', 'Tamil Nadu'), ('Pune', 'Maharashtra'),
        ('Kolkata', 'West Bengal'), ('Ahmedabad', 'Gujarat'), ('Jaipur', 'Rajasthan'),
        ('Lucknow', 'Uttar Pradesh')
    ]
    
    for i in range(1, NUM_LOCATIONS + 1):
        if i <= len(major_cities):
            city, state = major_cities[i-1]
        else:
            city = fake.city()
            state = fake.state()
        values.append(f"({i}, '{city}', '{state}')")
    
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

def generate_departments():
    lines = ["-- Departments", "INSERT INTO departments (dept_id, dept_name, location_id) VALUES"]
    values = []
    dept_names = ['Engineering', 'HR', 'Sales', 'Marketing', 'Finance', 'Operations', 'IT', 'Legal', 'Product', 'Support']
    
    for i in range(1, NUM_DEPARTMENTS + 1):
        dname = random.choice(dept_names) + (f" {i}" if i >len(dept_names) else "")
        loc_id = random.randint(1, NUM_LOCATIONS)
        values.append(f"({i * 10}, '{dname}', {loc_id})")
    
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

def generate_employees():
    lines = ["-- Employees", "INSERT INTO employees (emp_id, name, salary, dept_id, manager_id, hire_date) VALUES"]
    values = []
    
    # We need to act smart about managers. 
    # Let's say first 50 employees are top managers/directors (manager_id might be NULL or one of them)
    # The rest report to someone already existing.
    
    existing_ids = []
    
    for i in range(1, NUM_EMPLOYEES + 1):
        emp_id = 100 + i
        name = fake.name()
        salary = random.randint(30000, 200000)
        dept_id = random.randint(1, NUM_DEPARTMENTS) * 10
        hire_date = fake.date_between(start_date='-10y', end_date='today')
        
        manager_id = "NULL"
        
        # Logic: 
        # ID 101: CEO (NULL manager)
        # ID 102-110: VPs (Manage by 101)
        # Others: Managed by random person from existing list (bias towards recent ones to create depth or older ones to create width)
        
        if i == 1:
            manager_id = "NULL"
        elif i <= 10:
            manager_id = 101
        else:
            # Random manager from existing employees
            # To avoid cycles and ensure validity, manager must have lower ID (already inserted)
            # Pick from potential managers (anyone created so far)
            manager_id = random.choice(existing_ids)
            
        existing_ids.append(emp_id)
        values.append(f"({emp_id}, '{name.replace(chr(39), chr(39)+chr(39))}', {salary}, {dept_id}, {manager_id}, '{hire_date}')")
        
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

def generate_orders():
    lines = ["-- Orders", "INSERT INTO orders (order_id, customer_name, order_date, amount, product_category, emp_id) VALUES"]
    values = []
    
    categories = ['Electronics', 'Clothing', 'Home', 'Books', 'Groceries', 'Beauty', 'Sports']
    
    for i in range(1, NUM_ORDERS + 1):
        order_id = 1000 + i
        cust_name = fake.name()
        order_date = fake.date_between(start_date='-1y', end_date='today')
        amount = random.randint(500, 50000)
        category = random.choice(categories)
        # Random employee who "processed" this order (e.g. Sales rep)
        # We can pick any employee ID
        emp_id = random.randint(101, 100 + NUM_EMPLOYEES)
        
        values.append(f"({order_id}, '{cust_name.replace(chr(39), chr(39)+chr(39))}', '{order_date}', {amount}, '{category}', {emp_id})")
        
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)

if __name__ == "__main__":
    content = [
        generate_ddl(),
        generate_locations(),
        generate_departments(),
        generate_employees(),
        generate_orders()
    ]
    
    with open("schemas/employees.sql", "w") as f:
        f.write("\n\n".join(content))
        
    print(f"Successfully generated employees.sql with {NUM_EMPLOYEES} employees, {NUM_ORDERS} orders.")
