-- schemas/employees.sql
-- One beast schema for all employee, department, orders, hierarchy questions
-- Covers 95% of TCS, Infosys, Deloitte, Amazon SQL interviews 2025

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

-- Sample Data (Realistic & Rich)
INSERT INTO locations VALUES
(1, 'Bangalore', 'Karnataka'),
(2, 'Mumbai', 'Maharashtra'),
(3, 'Delhi', 'Delhi'),
(4, 'Hyderabad', 'Telangana');

INSERT INTO departments VALUES
(10, 'Engineering', 1),
(20, 'HR', 2),
(30, 'Sales', 3),
(40, 'Marketing', 1),
(50, 'Finance', 4);

INSERT INTO employees VALUES
(101, 'Rahul Sharma',     95000, 10, NULL, '2020-01-15'),
(102, 'Priya Verma',      88000, 10, 101,  '2021-03-20'),
(103, 'Amit Kumar',       72000, 20, 101,  '2022-06-10'),
(104, 'Sneha Patel',      99000, 10, 101,  '2019-11-01'),
(105, 'Vikram Singh',     78000, 30, NULL, '2020-07-22'),
(106, 'Neha Gupta',       85000, 30, 105,  '2023-01-30'),
(107, 'Karan Mehta',      92000, 10, 102,  '2022-08-05'),
(108, 'Anjali Desai',     68000, 20, 103,  '2023-05-12'),
(109, 'Rohan Kapoor',     82000, 40, NULL, '2021-09-18'),
(110, 'Meera Iyer',       75000, 50, NULL, '2022-11-30');

INSERT INTO orders VALUES
(1001, 'Rajesh Kumar',   '2025-01-05', 5000, 'Electronics', 102),
(1002, 'Sunita Sharma',  '2025-01-08', 3000, 'Clothing',    106),
(1003, 'Aryan Singh',    '2025-01-15', 8000, 'Electronics', 102),
(1004, 'Pooja Reddy',    '2025-02-10', 4500, 'Home',        106),
(1005, 'Karan Malhotra', '2025-02-20', 7000, 'Electronics', 107),
(1006, 'Meera Nair',     '2025-03-01', 2500, 'Books',       109),
(1007, 'Vikram Rao',     '2025-03-15', 6000, 'Electronics', 102),
(1008, 'Neha Joshi',     '2025-03-20', 3500, 'Clothing',    106);