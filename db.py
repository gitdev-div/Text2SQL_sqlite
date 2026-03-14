import sqlite3
import time
from tqdm import tqdm
# sqlite3  = built into Python, creates and manages the database
# time     = lets us pause so the progress bar is visible
# tqdm     = draws the progress bar in the terminal

# ── Database Schema — 3 tables with relationships ────────
#
#   departments                    employees                    employee_details
#   ──────────────────             ────────────────────         ─────────────────────────
#   id_department  PK  ◄───────── dept_id        FK            employee_id  PK  FK ──► employees.id
#   city_work                      id             PK  ◄──────── first_name
#   manager_name                   name                         last_name
#   secretary_name                 dept                         address
#   work_address                   salary                       phone
#   num_employees                  hire_year                    city
#                                                               email
#                                                               birth_date
#                                                               start_date
#                                                               id_department  FK ──► departments.id_department
#
#   Relationships:
#   • employees.dept_id              → departments.id_department   (many employees → one dept)
#   • employee_details.employee_id   → employees.id                (one detail row → one employee)
#   • employee_details.id_department → departments.id_department   (detail also links to dept)
# ─────────────────────────────────────────────────────────

steps = [
    "Opening database",
    "Dropping old tables",
    "Creating 3 tables with relationships",
    "Inserting departments data",
    "Inserting employees data",
    "Inserting employee details data",
    "Saving to disk",
]

conn   = None
cursor = None

for i, label in tqdm(enumerate(steps), total=len(steps), desc="Progress", ncols=60):
    time.sleep(0.4)

    if i == 0:
        # ── Step 1: open the database file ───────────────
        conn   = sqlite3.connect("company.db")
        cursor = conn.cursor()
        # PRAGMA foreign_keys = ON tells SQLite to enforce
        # the FK relationships we define in CREATE TABLE
        cursor.execute("PRAGMA foreign_keys = ON")

    elif i == 1:
        # ── Step 2: drop old tables (clean slate) ────────
        # drop in correct order — child tables first, then parent
        cursor.executescript("""
            DROP TABLE IF EXISTS employee_details;
            DROP TABLE IF EXISTS employees;
            DROP TABLE IF EXISTS departments;
        """)
        # if tables don't exist yet, DROP IF EXISTS does nothing
        # this lets us run db.py multiple times safely

    elif i == 2:
        # ── Step 3: create all 3 tables ──────────────────
        cursor.executescript("""

            -- ── TABLE 1: departments ──────────────────────
            -- Parent table — must be created BEFORE employees
            -- because employees.dept_id references it
            CREATE TABLE departments (
                id_department   INTEGER PRIMARY KEY,
                city_work       TEXT NOT NULL,
                manager_name    TEXT NOT NULL,
                secretary_name  TEXT,
                work_address    TEXT NOT NULL,
                num_employees   INTEGER DEFAULT 0
            );

            -- ── TABLE 2: employees ────────────────────────
            -- Original table + dept_id FK column added
            CREATE TABLE employees (
                id          INTEGER PRIMARY KEY,
                name        TEXT NOT NULL,
                dept        TEXT NOT NULL,
                salary      REAL NOT NULL,
                hire_year   INTEGER NOT NULL,
                dept_id     INTEGER,
                FOREIGN KEY (dept_id)
                    REFERENCES departments(id_department)
                    ON DELETE SET NULL
            );

            -- ── TABLE 3: employee_details ─────────────────
            -- Extended personal info — one row per employee
            CREATE TABLE employee_details (
                employee_id     INTEGER PRIMARY KEY,
                first_name      TEXT NOT NULL,
                last_name       TEXT NOT NULL,
                address         TEXT,
                phone           TEXT,
                city            TEXT,
                email           TEXT,
                birth_date      TEXT,
                start_date      TEXT,
                id_department   INTEGER,
                FOREIGN KEY (employee_id)
                    REFERENCES employees(id)
                    ON DELETE CASCADE,
                FOREIGN KEY (id_department)
                    REFERENCES departments(id_department)
                    ON DELETE SET NULL
            );
        """)

    elif i == 3:
        # ── Step 4: insert departments ────────────────────
        # 3 departments: 1=Engineering, 2=Marketing, 3=HR
        cursor.executemany("""
            INSERT INTO departments
                (id_department, city_work, manager_name, secretary_name, work_address, num_employees)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "Tel Aviv",   "Rachel Cohen",  "Dana Levi",      "Rothschild Blvd 22",  4),
            (2, "Haifa",      "Moshe Shapiro", "Tali Mizrahi",   "HaNassi Ave 10",      2),
            (3, "Jerusalem",  "Yael Goldberg", "Rina Ben-David", "Jaffa St 5",          2),
        ])

    elif i == 4:
        # ── Step 5: insert employees ──────────────────────
        # Added dept_id column linking to departments table
        cursor.executemany("""
            INSERT INTO employees (id, name, dept, salary, hire_year, dept_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "Alice",  "Engineering", 95000,  2019, 1),
            (2, "Bob",    "Marketing",   72000,  2020, 2),
            (3, "Carol",  "Engineering", 105000, 2017, 1),
            (4, "David",  "HR",          68000,  2021, 3),
            (5, "Eva",    "Engineering", 88000,  2022, 1),
            (6, "Frank",  "Marketing",   76000,  2018, 2),
            (7, "Grace",  "HR",          71000,  2020, 3),
            (8, "Henry",  "Engineering", 112000, 2015, 1),
        ])

    elif i == 5:
        # ── Step 6: insert employee details ───────────────
        cursor.executemany("""
            INSERT INTO employee_details
                (employee_id, first_name, last_name, address, phone,
                 city, email, birth_date, start_date, id_department)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (1, "Alice",  "Green",    "Herzl St 14",        "050-1111111", "Tel Aviv",   "alice@company.com",  "1990-03-15", "2019-06-01", 1),
            (2, "Bob",    "Brown",    "HaYarkon St 8",       "052-2222222", "Tel Aviv",   "bob@company.com",    "1988-07-22", "2020-01-15", 2),
            (3, "Carol",  "White",    "Masada St 3",         "054-3333333", "Haifa",      "carol@company.com",  "1985-11-30", "2017-03-01", 1),
            (4, "David",  "Black",    "Jaffa Rd 55",         "050-4444444", "Jerusalem",  "david@company.com",  "1992-01-10", "2021-09-01", 3),
            (5, "Eva",    "Silver",   "Dizengoff St 100",    "053-5555555", "Tel Aviv",   "eva@company.com",    "1995-05-20", "2022-02-14", 1),
            (6, "Frank",  "Gold",     "HaNassi Ave 7",       "052-6666666", "Haifa",      "frank@company.com",  "1987-09-05", "2018-11-01", 2),
            (7, "Grace",  "Stone",    "Ben Yehuda St 12",    "054-7777777", "Jerusalem",  "grace@company.com",  "1993-04-18", "2020-07-01", 3),
            (8, "Henry",  "Hill",     "Allenby St 33",       "050-8888888", "Tel Aviv",   "henry@company.com",  "1982-12-25", "2015-05-10", 1),
        ])

    elif i == 6:
        # ── Step 7: save and close ─────────────────────────
        conn.commit()
        conn.close()

print("\n✅ Done! Database is ready with 3 tables.\n")
print("   Tables created:")
print("      departments      - 3 rows  (id_department, city_work, manager_name, secretary_name, work_address, num_employees)")
print("      employees        - 8 rows  (id, name, dept, salary, hire_year, dept_id)")
print("      employee_details - 8 rows  (employee_id, first_name, last_name, address, phone, city, email, birth_date, start_date, id_department)")
print()
print("   Relationships:")
print("      employees.dept_id              -> departments.id_department   (ON DELETE SET NULL)")
print("      employee_details.employee_id   -> employees.id                (ON DELETE CASCADE)")
print("      employee_details.id_department -> departments.id_department   (ON DELETE SET NULL)")
print()
