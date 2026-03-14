# ── SHARED SCHEMA ────────────────────────────────────────
# Single source of truth for the database structure.
# Import with:  from schema import SCHEMA
#
# Kept compact on purpose — fewer tokens = faster AI response.
# The AI only needs column names, types, FK links, and
# example values for text fields (so it writes correct WHERE clauses).
# ─────────────────────────────────────────────────────────

SCHEMA = """
SQLite database: company.db

TABLE departments
  id_department  INT   PK
  city_work      TEXT  -- 'Tel Aviv', 'Haifa', 'Jerusalem'
  manager_name   TEXT  -- 'Rachel Cohen', 'Moshe Shapiro', 'Yael Goldberg'
  secretary_name TEXT  -- 'Dana Levi', 'Tali Mizrahi', 'Rina Ben-David'
  work_address   TEXT  -- 'Rothschild Blvd 22', 'HaNassi Ave 10', 'Jaffa St 5'
  num_employees  INT

TABLE employees
  id         INT   PK
  name       TEXT  -- 'Alice','Bob','Carol','David','Eva','Frank','Grace','Henry'
  dept       TEXT  -- 'Engineering', 'Marketing', 'HR'
  salary     REAL  -- 68000 to 112000
  hire_year  INT   -- 2015 to 2022
  dept_id    INT   FK → departments.id_department

TABLE employee_details
  employee_id    INT   PK, FK → employees.id
  first_name     TEXT
  last_name      TEXT  -- 'Green','Brown','White','Black','Silver','Gold','Stone','Hill'
  address        TEXT
  phone          TEXT  -- '050-1111111'
  city           TEXT  -- 'Tel Aviv', 'Haifa', 'Jerusalem'
  email          TEXT  -- 'alice@company.com'
  birth_date     TEXT  -- YYYY-MM-DD
  start_date     TEXT  -- YYYY-MM-DD
  id_department  INT   FK → departments.id_department

JOINS
  employees      → departments      ON employees.dept_id = departments.id_department
  emp_details    → employees        ON employee_details.employee_id = employees.id
  emp_details    → departments      ON employee_details.id_department = departments.id_department
"""
