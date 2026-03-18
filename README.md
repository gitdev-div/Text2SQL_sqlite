# Text2SQL — Natural Language to SQL

> Type a question in plain English or Hebrew. Get an answer instantly.

**Powered by:** Python · Flask · OpenRouter API · Google Gemini 2.5 Flash · SQLite · Docker

🔗 **Repository:** https://github.com/gitdev-div/Text2SQL_sqlite

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![OpenRouter](https://img.shields.io/badge/OpenRouter-API-orange)
![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-purple)
![SQLite](https://img.shields.io/badge/SQLite-3-lightblue)
![Docker](https://img.shields.io/badge/Docker-ready-blue)

---

## Table of Contents

- [What It Does](#what-it-does)
- [How It Works — Step by Step](#how-it-works--step-by-step)
- [The Database](#the-database)
- [Project Files](#project-files)
- [Quick Start](#quick-start)
- [Running with Docker](#running-with-docker)
- [API Key Setup](#api-key-setup)
- [Example Questions](#example-questions)
- [AI Models — Auto Fallback](#ai-models--auto-fallback)
- [Git Workflow](#git-workflow)
- [Troubleshooting](#troubleshooting)

---

## What It Does

Text2SQL is a web application that lets you query a database using plain language — no SQL knowledge required.

```
You type:    "Who earns the most?"
App returns: "Henry Hill earns the most with a salary of $112,000."
             + the SQL query that was generated
```

It supports **English and Hebrew** questions, runs on a **Flask web server**, and uses **Google Gemini AI** to translate your question into SQL.

---

## How It Works — Step by Step

### The Full Pipeline

```
User types question
        │
        ▼
┌─────────────────┐
│   Flask Web UI  │  web.py receives the POST request
│   (web.py)      │  extracts question from request.form
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│      Prompt Engineering         │
│                                 │
│  System instruction +           │
│  Database schema +              │  schema.py provides this
│  User question                  │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│     OpenRouter API          │  openrouter.py sends HTTP request
│                             │
│  Primary: gemini-2.5-flash  │
│  Fallback 1: 2.5-flash-prev │  auto fallback on rate limit
│  Fallback 2: 2.0-flash-001  │
│  Fallback 3: 2.0-flash-lite │
└────────┬────────────────────┘
         │ returns raw SQL string
         ▼
┌─────────────────────────────┐
│     SQL Cleaning            │
│  Remove markdown fences     │  model sometimes adds backticks
│  Find first SELECT keyword  │
│  Strip whitespace           │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│     SQLite Database         │  company.db
│  cursor.execute(sql)        │
│  rows = cursor.fetchall()   │
└────────┬────────────────────┘
         │ raw rows + column names
         ▼
┌─────────────────────────────┐
│   AI Answer Generation      │
│  Send rows back to Gemini   │  second AI call
│  "Explain this in English"  │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│   Flask Response            │
│  render_template(           │
│    answer, sql, lang        │
│  )                          │
└─────────────────────────────┘
         │
         ▼
    Browser shows result
```

---

### Step 1 — User Input

The user types a question in the browser text box (web) or directly in the terminal (CLI).

**Web** (`web.py`):
```python
@app.route("/", methods=["GET", "POST"])
def home():
    question = request.form["question"].strip()
    lang     = request.form.get("lang", "en")   # "en" or "he"
```

**CLI** (`main.py`):
```python
question = input("Ask in plain English: ").strip()
```

---

### Step 2 — Prompt Engineering

Python builds a structured prompt with three parts:

1. **System instruction** — tells Gemini exactly what to do
2. **Database schema** — which tables and columns exist
3. **User's question** — what to translate to SQL

```python
SQL_SYSTEM = (
    "You are an expert SQLite SQL writer. "
    "Return ONLY the raw SQL query — nothing else. "
    "Do NOT use markdown or backticks. "
    "Your entire response must be a single valid SQL statement."
)

prompt = f"Database schema:\n{SCHEMA}\n\nQuestion: {question}"
```

The schema (`schema.py`) tells Gemini what exists in the database:

```
TABLE employees
  id         INT   PK
  name       TEXT  -- 'Alice','Bob','Carol'...
  dept       TEXT  -- 'Engineering', 'Marketing', 'HR'
  salary     REAL  -- 68000 to 112000
  hire_year  INT   -- 2015 to 2022
  dept_id    INT   FK -> departments.id_department
```

Without the schema, Gemini would guess column names and get them wrong.

---

### Step 3 — Gemini Translates to SQL

`openrouter.py` sends the prompt to OpenRouter via HTTP POST. OpenRouter routes it to Google Gemini.

```python
response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "model": "google/gemini-2.5-flash",
        "messages": [
            {"role": "system", "content": SQL_SYSTEM},
            {"role": "user",   "content": prompt}
        ]
    }
)
sql = response.json()["choices"][0]["message"]["content"].strip()
```

**Input → Output examples:**

| Question | Generated SQL |
|---|---|
| Who earns the most? | `SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 1` |
| Show employees from Tel Aviv | `SELECT ed.first_name, ed.last_name FROM employees e JOIN employee_details ed ON e.id = ed.employee_id WHERE ed.city = 'Tel Aviv'` |
| Average salary per department | `SELECT dept, ROUND(AVG(salary),0) AS avg FROM employees GROUP BY dept` |

---

### Step 4 — SQL Cleaning

The model sometimes wraps its response in markdown even though we told it not to. The cleaning step strips these:

```python
sql = sql.strip()
if sql.startswith("```"):
    sql = sql.split("\n", 1)[-1]    # remove ```sql line
    sql = sql.rsplit("```", 1)[0]   # remove closing ```
sql = sql.strip()

# If model echoed the question first, find the actual SQL
for kw in ("SELECT", "INSERT", "UPDATE", "DELETE", "WITH"):
    idx = sql.upper().find(kw)
    if idx != -1:
        sql = sql[idx:]
        break
```

---

### Step 5 — Execute on SQLite

The cleaned SQL runs against `company.db`:

```python
conn   = sqlite3.connect("company.db")
cursor = conn.cursor()
cursor.execute(sql)
rows = cursor.fetchall()                   # list of tuples
cols = [d[0] for d in cursor.description] # column names
conn.close()
```

---

### Step 6 — AI Explanation

The raw database results are sent back to Gemini for a second call — to generate a human-readable answer in the chosen language:

```python
answer_prompt = (
    f'A user asked: "{question}"\n\n'
    f"The database returned:\n"
    f"Columns: {cols}\n"
    f"Rows: {rows}"
)
answer, used_model = send_message(answer_prompt, system=ANSWER_SYSTEM_EN)
```

**Example:**
```
Rows:   [("Henry", 112000)]
Answer: "Henry earns the most with a salary of $112,000."
```

---

### Step 7 — Display in Browser

Flask renders the HTML template with all the results:

```python
return render_template("index.html",
    question   = question,
    answer     = answer,       # AI plain-language explanation
    sql        = sql,          # generated SQL shown to user
    used_model = used_model,   # which Gemini model answered
    lang       = lang,         # "en" or "he"
)
```

---

## The Database

`company.db` is a SQLite database with **3 linked tables** and **8 employees**. Created by running `python db.py`.

### Schema

```
departments                    employees                    employee_details
──────────────────────         ──────────────────────       ─────────────────────────
id_department  PK  ◄─────────  dept_id        FK           employee_id  PK FK -> employees
city_work                      id             PK  ◄──────── first_name
manager_name                   name                         last_name
secretary_name                 dept                         address
work_address                   salary                       phone
num_employees                  hire_year                    city
                                                            email
                                                            birth_date
                                                            start_date
                                                            id_department FK -> departments
```

### Sample Data

| Name | Dept | Salary | City |
|---|---|---|---|
| Henry Hill | Engineering | $112,000 | Tel Aviv |
| Carol White | Engineering | $105,000 | Haifa |
| Alice Green | Engineering | $95,000 | Tel Aviv |
| Eva Silver | Engineering | $88,000 | Tel Aviv |
| Frank Gold | Marketing | $76,000 | Haifa |
| Bob Brown | Marketing | $72,000 | Tel Aviv |
| Grace Stone | HR | $71,000 | Jerusalem |
| David Black | HR | $68,000 | Jerusalem |

### Foreign Keys

| Relationship | On Delete |
|---|---|
| `employees.dept_id` -> `departments.id_department` | SET NULL |
| `employee_details.employee_id` -> `employees.id` | CASCADE |
| `employee_details.id_department` -> `departments.id_department` | SET NULL |

---

## Project Files

| File | What it does |
|---|---|
| `web.py` | Flask web app — main interface at localhost:5000 |
| `main.py` | CLI: question -> SQL -> results (full pipeline) |
| `app.py` | CLI with in-memory database (no file needed) |
| `translate.py` | Translate question to SQL only, no execution |
| `query.py` | Run any SQL manually against company.db |
| `read.py` | Print all 3 tables to the terminal |
| `ai.py` | Test OpenRouter connection |
| `test_api.py` | Full API test with streaming response |
| `list_models.py` | List available Gemini models on OpenRouter |
| `db.py` | Create company.db with 3 tables and sample data |
| `openrouter.py` | OpenRouter API client with auto model fallback |
| `api_keys.py` | Secure key loading: Docker Secret -> env var -> keyring |
| `schema.py` | Database schema string sent to Gemini |
| `templates/index.html` | Flask HTML template |
| `Dockerfile` | Docker container definition |
| `docker-compose.yml` | Docker Compose for local development |
| `docker-compose.prod.yml` | Docker Compose with Docker Secrets for production |
| `.gitignore` | Prevents API keys and database from being committed |

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/gitdev-div/Text2SQL_sqlite.git
cd Text2SQL_sqlite
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up your API key

Get a free key at: **https://openrouter.ai/keys**

```powershell
# Windows — save securely in Windows Credential Manager:
python -c "import keyring; keyring.set_password('openrouter', 'api_key', 'sk-or-v1-...')"
```

```bash
# Mac / Linux — environment variable:
export OPENROUTER_API_KEY="sk-or-v1-..."
```

### 4. Create the database

```bash
python db.py
```

### 5. Run

```bash
python web.py
```

Open: **http://localhost:5000**

---

## Running with Docker

Docker runs the entire app in a container — identical on Windows, Linux, and Mac.

### Local development

**Step 1 — Create `.env` file in the project folder:**
```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

**Step 2 — Build and run:**
```bash
docker compose up --build
```

**Step 3 — Open the app:**
```
http://localhost:5000
```

**Stop:**
```bash
docker compose down
```

### Production (Linux server) — Docker Secrets

The API key is encrypted inside Docker — never written to disk as plain text.

```bash
# Initialize Docker Swarm (required for secrets):
docker swarm init

# Create the encrypted secret (done once):
echo "sk-or-v1-your-key-here" | docker secret create openrouter_key -

# Run with production config:
docker compose -f docker-compose.prod.yml up --build
```

### Why Docker?

| Without Docker | With Docker |
|---|---|
| Must install Python + libraries on every machine | Nothing to install on the host |
| Setup differs on Windows vs Linux | Identical environment everywhere |
| Hard to deploy to a server | One command on any machine |

---

## API Key Setup

The key is **never stored in any code file**. Three storage methods supported, checked in order:

### 1. Docker Secret — most secure, for production
```bash
echo "sk-or-v1-..." | docker secret create openrouter_key -
```

### 2. Environment Variable — local development
```powershell
# Windows PowerShell:
$env:OPENROUTER_API_KEY = "sk-or-v1-..."
```
```bash
# Or in .env file:
OPENROUTER_API_KEY=sk-or-v1-...
```

### 3. Windows Credential Manager — local Windows
```powershell
# Save:
python -c "import keyring; keyring.set_password('openrouter', 'api_key', 'sk-or-v1-...')"

# Verify:
python -c "import keyring; print(keyring.get_password('openrouter', 'api_key'))"
```

### What is protected by .gitignore

```
.env           never committed
company.db     recreated locally with db.py
__pycache__/   Python cache files
```

---

## Example Questions

### Level 1 — Simple
```
How many employees are there?
Who earns the most?
What is the average salary?
Show all employees in Engineering
```

### Level 2 — Medium (JOIN 2 tables)
```
Show the full name and salary of all employees
Which employees live in Tel Aviv?
Show all employees with their department manager
What is the average salary per department?
```

### Level 3 — Hard (JOIN 3 tables)
```
Show full name, salary, home city and work city for all employees
Which employees live in a different city than their office?
Who is the highest paid in each department? Show full name and manager
```

### Level 4 — Very Hard (subqueries)
```
Which employees earn more than the average salary of their department?
Show employees who share their hire year with at least one other employee
Rank all employees by salary within their department (1 = highest in dept)
```

### Level 5 — Expert (CTEs + window functions)
```
Show a running total of salary ordered by hire year
Find departments where every employee earns above the company average
Using a CTE, show each department's share of the total company salary budget
```

**Hebrew:**
```
מי מרוויח הכי הרבה?
כמה עובדים יש בכל מחלקה?
הצג עובדים שגרים בתל אביב
אילו עובדים מרוויחים יותר מהממוצע הכללי?
```

---

## AI Models — Auto Fallback

If a model hits a rate limit (429), `openrouter.py` automatically tries the next one:

| Priority | Model | Role |
|---|---|---|
| 1 | `google/gemini-2.5-flash` | Primary |
| 2 | `google/gemini-2.5-flash-preview-09-2025` | Fallback 1 |
| 3 | `google/gemini-2.0-flash-001` | Fallback 2 |
| 4 | `google/gemini-2.0-flash-lite-001` | Fallback 3 |

Also handles: `400` (unavailable), `402` (no credits), `401/403` (invalid key), `502/503` (server down), timeout.

---

## Git Workflow

After making any change to the code:

```bash
git add .
git commit -m "describe what changed"
git push
```

Or use the **Source Control** panel in VS Code (branch icon in the left sidebar).

### What goes to GitHub

| File | Goes to GitHub? |
|---|---|
| All `.py` files | Yes |
| `Dockerfile`, `docker-compose.yml` | Yes |
| `requirements.txt`, `README.md` | Yes |
| `.env` | No — stays on your machine |
| `company.db` | No — recreated with `db.py` |

---

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `401 Unauthorized` | Invalid API key | Create new key at openrouter.ai/keys |
| `402 Payment Required` | No credits | Add credits at openrouter.ai/settings/credits |
| `429 Rate Limited` | Too many requests | Auto-handled by fallback |
| `ERR_EMPTY_RESPONSE` | Flask on 127.0.0.1 | Use `app.run(host="0.0.0.0")` |
| `company.db not found` | DB not created | Run `python db.py` |
| `ModuleNotFoundError` | Missing library | Run `pip install -r requirements.txt` |
| Docker won't stop with Ctrl+C | Known Docker issue | Run `docker compose down` |

---

*Built with Python 3.11 · SQLite · Flask · OpenRouter API · Gemini 2.5 Flash · Docker*
