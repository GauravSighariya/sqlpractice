Subqueries & CTE (10 Questions)
2nd highest salary (subquery). ( Medium ) ( Infosys )
( SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees); )
2. Employees above overall average. ( Medium ) ( TCS )
( SELECT * FROM employees WHERE salary > (SELECT AVG(salary) FROM employees); )
3. Correlated subquery for dept max. ( Hard ) ( Deloitte )
( SELECT * FROM employees e WHERE salary = (SELECT MAX(salary) FROM employees WHERE department = e.department); )
4. EXISTS for depts with employees. ( Medium ) ( Infosys )
( SELECT * FROM departments d WHERE EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.id); )
5. Simple CTE for recursive hierarchy. ( Hard ) ( TCS )
( WITH RECURSIVE hierarchy AS (SELECT id, name, manager_id FROM employees WHERE manager_id IS NULL UNION ALL SELECT e.id, e.name, e.manager_id FROM employees e JOIN hierarchy h ON e.manager_id = h.id) SELECT * FROM hierarchy; )
6. IN subquery for multiple depts. ( Medium ) ( Deloitte )
7 . ALL/ANY for salary > all depts. ( Hard ) ( Infosys )
8. Derived table (subquery in FROM). ( Medium ) ( TCS )
9. Non-correlated subquery count. ( Easy ) ( Deloitte )
10 . CTE for median salary. ( Hard ) ( Infosys )
 add these also


Window Functions (10 Questions) 
ROW_NUMBER() for ranking employees. ( Medium ) ( TCS )
SELECT name, salary, ROW_NUMBER() OVER (ORDER BY salary DESC) rn FROM employees;

RANK() vs DENSE_RANK() for ties.  ( Medium ) ( Infosys )
SELECT name, salary, RANK() OVER (ORDER BY salary DESC) rank FROM employees;

Running total of salaries by dept. ( Medium ) (Deloitte)
SELECT name, salary, SUM(salary) OVER (PARTITION BY department ORDER BY id) running_total FROM employees;

LAG() for previous salary.  (  Hard ). ( TCS )
SELECT name, salary, LAG(salary) OVER (ORDER BY id) prev_salary FROM employees;

NTILE(4) for quartiles.   (Hard) (Deloitte)
SELECT name, salary, NTILE(4) OVER (ORDER BY salary) quartile FROM employees;

FIRST_VALUE() for dept head.  (Hard)(Deloitte)
SELECT name, salary, FIRST_VALUE(name) OVER (PARTITION BY department ORDER BY salary DESC) top_earner FROM employees;

Percentile rank.  (Hard) (TCS)
SELECT name, salary, PERCENT_RANK() OVER (ORDER BY salary) pct FROM employees;

Moving average (window frame).  (Hard) (Infosys)
SELECT name, salary, AVG(salary) OVER (ORDER BY id ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) moving_avg FROM employees;

LEAD() for next year's sales.   (Medium) (Deloitte)
SELECT year, sales, LEAD(sales) OVER (ORDER BY year) next_year FROM yearly_sales;

CUME_DIST() for cumulative distribution.  (Hard) (TCS)
SELECT name, salary, CUME_DIST() OVER (ORDER BY salary) cum_dist FROM employees;


Advanced & Tricky (10 Questions) – Deloitte Case Rounds

PIVOT rows to columns (salaries by dept).  (Hard). (Deloitte)
SELECT * FROM (SELECT dept, salary FROM employees) PIVOT (MIN(salary) FOR dept IN ('HR', 'IT'));


Find gaps in sequence (missing IDs).   (Hard) (Infosys)
SELECT (SELECT MIN(id) FROM employees e2 WHERE e2.id > e1.id + 1) AS gap FROM employees e1 WHERE EXISTS (SELECT 1 FROM employees e2 WHERE e2.id > e1.id + 1);


JSON extract in query.  (Hard) (Infosys)
SELECT JSON_EXTRACT(data, '$.name') FROM json_table;

String split and aggregate.  (Medium) ( Deloitte )
SELECT name, STRING_SPLIT(email, '@')[1] domain FROM users;

Find islands (consecutive dates).  (Hard) (Infosys)
WITH gaps AS (SELECT *, LAG(date) OVER (ORDER BY date) prev FROM admissions) SELECT * FROM gaps WHERE date > prev + 1;

7. Real-World Scenarios (5 Questions) – All Companies

Find missing dates in sales.  (Hard) (TCS)
WITH all_dates AS (SELECT date FROM generate_series('2025-01-01'::date, '2025-01-31', '1 day') date) SELECT ad.date FROM all_dates ad LEFT JOIN sales s ON ad.date = s.date WHERE s.date IS NULL;

Consecutive login streaks.  (Hard) (Deloitte)
SELECT user_id, MAX(streak) FROM (SELECT user_id, login_date - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) grp, COUNT(*) streak FROM logins GROUP BY user_id, grp) t GROUP BY user_id;

Top 3 products per category.  (Medium) (Infosys)
SELECT * FROM (SELECT product, category, sales, ROW_NUMBER() OVER (PARTITION BY category ORDER BY sales DESC) rn FROM products) WHERE rn <= 3;





 