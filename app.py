import sqlite3
import time
from tqdm import tqdm
from openrouter import send_message
from api_keys import get_api_key
# sqlite3      = built into Python, talks to the database
# tqdm         = draws the progress bar in the terminal
# send_message = our OpenRouter helper (replaces google.generativeai)
# get_api_key  = loads the API key safely from environment variable

# ── System instruction for SQL generation ────────────────
SQL_SYSTEM = (
    "You are an expert SQLite SQL writer. "
    "Return ONLY the raw SQL query — nothing else. "
    "Do NOT repeat the question. Do NOT add explanations. "
    "Do NOT use markdown or backticks. "
    "Your entire response must be a single valid SQL statement."
)

# ── In-memory schema (app.py uses :memory: so no db file needed) ─
SCHEMA = """
Tables: departments, employees, employee_details

TABLE departments:
  id_department INTEGER PK | city_work TEXT | manager_name TEXT
  secretary_name TEXT | work_address TEXT | num_employees INTEGER

TABLE employees:
  id INTEGER PK | name TEXT | dept TEXT | salary REAL | hire_year INTEGER
  dept_id INTEGER FK→departments.id_department

TABLE employee_details:
  employee_id INTEGER PK FK→employees.id | first_name TEXT | last_name TEXT
  address TEXT | phone TEXT | city TEXT | email TEXT
  birth_date TEXT (YYYY-MM-DD) | start_date TEXT (YYYY-MM-DD)
  id_department INTEGER FK→departments.id_department

Values in dept: 'Engineering', 'Marketing', 'HR'
Values in city_work / city: 'Tel Aviv', 'Haifa', 'Jerusalem'
"""

# ── 6 steps with progress bar ─────────────────────────────
steps = [
    "Connecting to in-memory database",
    "Creating tables & inserting data",
    "Validating API key",
    "Generating SQL from your question",
    "Running the query",
    "Showing results",
]

conn   = None
cursor = None
sql    = None
rows   = None
cols   = None

for i, label in tqdm(enumerate(steps), total=len(steps), desc="Progress", ncols=60):
    time.sleep(0.4)

    if i == 0:
        conn   = sqlite3.connect(":memory:")
        cursor = conn.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")

    elif i == 1:
        cursor.executescript("""
            CREATE TABLE departments (
                id_department  INTEGER PRIMARY KEY,
                city_work      TEXT NOT NULL,
                manager_name   TEXT NOT NULL,
                secretary_name TEXT,
                work_address   TEXT NOT NULL,
                num_employees  INTEGER DEFAULT 0
            );
            CREATE TABLE employees (
                id         INTEGER PRIMARY KEY,
                name       TEXT NOT NULL,
                dept       TEXT NOT NULL,
                salary     REAL NOT NULL,
                hire_year  INTEGER NOT NULL,
                dept_id    INTEGER,
                FOREIGN KEY (dept_id) REFERENCES departments(id_department)
            );
            CREATE TABLE employee_details (
                employee_id    INTEGER PRIMARY KEY,
                first_name     TEXT NOT NULL,
                last_name      TEXT NOT NULL,
                address        TEXT,
                phone          TEXT,
                city           TEXT,
                email          TEXT,
                birth_date     TEXT,
                start_date     TEXT,
                id_department  INTEGER,
                FOREIGN KEY (employee_id)   REFERENCES employees(id) ON DELETE CASCADE,
                FOREIGN KEY (id_department) REFERENCES departments(id_department)
            );
            INSERT INTO departments VALUES (1,'Tel Aviv','Rachel Cohen','Dana Levi','Rothschild Blvd 22',4);
            INSERT INTO departments VALUES (2,'Haifa','Moshe Shapiro','Tali Mizrahi','HaNassi Ave 10',2);
            INSERT INTO departments VALUES (3,'Jerusalem','Yael Goldberg','Rina Ben-David','Jaffa St 5',2);
            INSERT INTO employees VALUES (1,'Alice','Engineering',95000,2019,1);
            INSERT INTO employees VALUES (2,'Bob','Marketing',72000,2020,2);
            INSERT INTO employees VALUES (3,'Carol','Engineering',105000,2017,1);
            INSERT INTO employees VALUES (4,'David','HR',68000,2021,3);
            INSERT INTO employees VALUES (5,'Eva','Engineering',88000,2022,1);
            INSERT INTO employees VALUES (6,'Frank','Marketing',76000,2018,2);
            INSERT INTO employees VALUES (7,'Grace','HR',71000,2020,3);
            INSERT INTO employees VALUES (8,'Henry','Engineering',112000,2015,1);
            INSERT INTO employee_details VALUES (1,'Alice','Green','Herzl St 14','050-1111111','Tel Aviv','alice@company.com','1990-03-15','2019-06-01',1);
            INSERT INTO employee_details VALUES (2,'Bob','Brown','HaYarkon St 8','052-2222222','Tel Aviv','bob@company.com','1988-07-22','2020-01-15',2);
            INSERT INTO employee_details VALUES (3,'Carol','White','Masada St 3','054-3333333','Haifa','carol@company.com','1985-11-30','2017-03-01',1);
            INSERT INTO employee_details VALUES (4,'David','Black','Jaffa Rd 55','050-4444444','Jerusalem','david@company.com','1992-01-10','2021-09-01',3);
            INSERT INTO employee_details VALUES (5,'Eva','Silver','Dizengoff St 100','053-5555555','Tel Aviv','eva@company.com','1995-05-20','2022-02-14',1);
            INSERT INTO employee_details VALUES (6,'Frank','Gold','HaNassi Ave 7','052-6666666','Haifa','frank@company.com','1987-09-05','2018-11-01',2);
            INSERT INTO employee_details VALUES (7,'Grace','Stone','Ben Yehuda St 12','054-7777777','Jerusalem','grace@company.com','1993-04-18','2020-07-01',3);
            INSERT INTO employee_details VALUES (8,'Henry','Hill','Allenby St 33','050-8888888','Tel Aviv','henry@company.com','1982-12-25','2015-05-10',1);
        """)
        conn.commit()

    elif i == 2:
        get_api_key()
        # raises a clear error if OPENROUTER_API_KEY is not set

    elif i == 3:
        print("\n")
        print("📋 Tables: departments | employees | employee_details")
        print("─" * 60)
        question = input("💬 Ask a question: ").strip()

        prompt = f"Database schema:\n{SCHEMA}\n\nQuestion: {question}"
        sql, used_model = send_message(prompt, system=SQL_SYSTEM)

        print(f"\n📝 Generated SQL: {sql}")
        print(f"📌 Model used:    {used_model}")

    elif i == 4:
        cursor.execute(sql)
        rows = cursor.fetchall()
        cols = [d[0] for d in cursor.description]

    elif i == 5:
        print("\n\n✅ RESULTS")
        print("─" * 60)
        print("  |  ".join(cols))
        print("─" * 60)
        for row in rows:
            print("  |  ".join(str(v) for v in row))
        print("─" * 60)

print("\n🎉 Done!\n")
