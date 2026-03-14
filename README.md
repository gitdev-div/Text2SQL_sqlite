![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-2.0-green)
![OpenRouter](https://img.shields.io/badge/OpenRouter-API-orange)
![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-purple)
![SQLite](https://img.shields.io/badge/SQLite-3-lightblue)
![License](https://img.shields.io/badge/License-Private-red)
# Text2SQL — OpenRouter + Gemini Edition

A natural language to SQL converter that translates plain English (or Hebrew) questions into SQL queries and runs them against a SQLite database.

Built with **Python**, **Flask**, **OpenRouter API**, and **Gemini 2.5 Flash**.

🔗 **Repository:** https://github.com/gitdev-div/Text2SQL_sqlite

---

## 📋 Table of Contents

- [What It Does](#what-it-does)
- [Project Structure](#project-structure)
- [Database Schema](#database-schema)
- [Quick Start](#quick-start)
- [API Key Setup](#api-key-setup)
- [Running the App](#running-the-app)
- [Git & GitHub Setup](#git--github-setup)
- [Daily Git Workflow](#daily-git-workflow)
- [AI Models — Auto Fallback](#ai-models--auto-fallback)
- [Example Questions](#example-questions)

---

## What It Does

1. You type a question in plain English or Hebrew
2. Gemini AI translates it to a SQL query
3. The query runs on `company.db`
4. The result is explained back in plain language

Supports both a **web interface** (Flask) and a **CLI**.

---

## Project Structure

| File | Role |
|---|---|
| `web.py` | Flask web app — main interface at localhost:5000 |
| `main.py` | CLI: question → SQL → results |
| `app.py` | CLI with in-memory DB (no file needed) |
| `openrouter.py` | OpenRouter API client with auto model fallback |
| `api_keys.py` | Secure API key loading (Windows Credential Manager) |
| `schema.py` | Single source of truth for the DB schema |
| `db.py` | Creates `company.db` with 3 tables and sample data |
| `translate.py` | Translates a question to SQL only (no execution) |
| `query.py` | Run any SQL manually against company.db |
| `read.py` | Prints all 3 tables to the terminal |
| `ai.py` | Tests OpenRouter connection |
| `list_models.py` | Lists available Gemini models on OpenRouter |
| `test_api.py` | Tests API key and streaming response |
| `templates/index.html` | Flask HTML template |
| `.gitignore` | Protects API keys and DB from being committed |

---

## Database Schema

3 tables with foreign key relationships:

```
departments                    employees                    employee_details
──────────────────             ──────────────────────       ────────────────────────
id_department  PK ◄──────────  dept_id        FK           employee_id  PK FK → employees.id
city_work                      id             PK  ◄──────── first_name
manager_name                   name                         last_name
secretary_name                 dept                         address
work_address                   salary                       phone
num_employees                  hire_year                    city
                                                            email
                                                            birth_date
                                                            start_date
                                                            id_department  FK → departments
```

**Sample data:** 3 departments (Tel Aviv, Haifa, Jerusalem) · 8 employees · full contact details

**Foreign Keys:**

| FK | References | On Delete |
|---|---|---|
| `employees.dept_id` | `departments.id_department` | SET NULL |
| `employee_details.employee_id` | `employees.id` | CASCADE |
| `employee_details.id_department` | `departments.id_department` | SET NULL |

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/gitdev-div/Text2SQL_sqlite.git
cd Text2SQL_sqlite
```

### 2. Install dependencies

```bash
pip install requests flask tqdm keyring
```

### 3. Set up your API key

Get a free key at: https://openrouter.ai/keys

```powershell
# Windows — save key securely in Windows Credential Manager:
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

Creates `company.db` with 3 tables and 19 rows of sample data.

### 5. Run

```bash
python web.py
```

Open your browser at: **http://localhost:5000**

---

## API Key Setup

The key is stored securely in **Windows Credential Manager** — never in any file.

```powershell
# Save the key (run once):
python -c "import keyring; keyring.set_password('openrouter', 'api_key', 'sk-or-v1-...')"

# Verify it was saved:
python -c "import keyring; print(keyring.get_password('openrouter', 'api_key'))"

# Delete the key if needed:
python -c "import keyring; keyring.delete_password('openrouter', 'api_key')"
```

Alternatively, set an environment variable:

```powershell
# Windows PowerShell:
$env:OPENROUTER_API_KEY = "sk-or-v1-..."
```

---

## Running the App

| Command | What it does |
|---|---|
| `python web.py` | Web app at localhost:5000 — main interface |
| `python main.py` | CLI: type a question, get SQL + results |
| `python app.py` | CLI with in-memory DB (no db.py needed) |
| `python translate.py` | Translate a question to SQL only |
| `python query.py` | Run raw SQL manually |
| `python read.py` | Print all 3 tables |
| `python ai.py` | Test OpenRouter connection |
| `python test_api.py` | Full API test with streaming |
| `python db.py` | Recreate the database from scratch |

---

## Git & GitHub Setup

### First time — connect your local project to GitHub

```powershell
# 1. Navigate to your project folder
cd "C:\path\to\your\project"

# 2. Initialize Git
git init

# 3. Add all files (.gitignore will exclude company.db and keys)
git add .

# 4. Check what will be committed — company.db should NOT appear
git status

# 5. Create the first commit
git commit -m "Initial commit: Text2SQL project"

# 6. Connect to GitHub (replace with your repo URL)
git remote add origin https://github.com/your-username/your-repo.git
git branch -M main

# 7. Push to GitHub
git push -u origin master
```

### Authentication — Personal Access Token

GitHub does not accept your regular password in the terminal. You need a Personal Access Token:

1. Go to: **github.com → Profile photo → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token**
2. Set expiration: 90 days
3. Check the **repo** scope
4. Click **Generate token** — copy it immediately (shown only once)
5. Use it as your password when Git asks

```powershell
# Or embed the token directly in the remote URL:
git remote remove origin
git remote add origin https://YOUR_TOKEN@github.com/username/repo.git
git push -u origin master
```

### What is NOT uploaded to GitHub

The `.gitignore` file protects:

```
company.db        ← recreated locally with db.py
.env / *.env      ← API keys
__pycache__/      ← Python cache files
.DS_Store         ← macOS system files
Thumbs.db         ← Windows system files
```

---

## Daily Git Workflow

After making any change to the code:

```powershell
# 1. Check what changed
git status

# 2. Stage all changes
git add .

# 3. Commit with a descriptive message
git commit -m "describe what you changed"

# 4. Push to GitHub
git push
```

Or use the **Source Control** panel in VS Code (the branch icon in the left sidebar) — stage, commit, and sync without any terminal commands.

### Good commit message examples

```
Add SQL cleaning to web.py
Fix 401 auth error in openrouter.py
Remove employees table from index.html
Update SYSTEM prompt for better SQL accuracy
Add level 5 expert questions to questions_for_DB.txt
```

---

## AI Models — Auto Fallback

If a model hits a rate limit (429 error), `openrouter.py` automatically tries the next one:

| Priority | Model | Role |
|---|---|---|
| 1 | `google/gemini-2.5-flash` | Primary |
| 2 | `google/gemini-2.5-flash-preview-09-2025` | Fallback 1 |
| 3 | `google/gemini-2.0-flash-001` | Fallback 2 |
| 4 | `google/gemini-2.0-flash-lite-001` | Fallback 3 |

---

## Example Questions

**English:**
```
Who earns the most?
Show employees from Tel Aviv
What is the average salary in Engineering?
Which employees earn more than 90000?
Show employees who share their hire year with at least one other employee
Who is the manager of the Engineering department?
Show the top 3 highest paid employees with full name and department
```

**Hebrew:**
```
מי מרוויח הכי הרבה?
כמה עובדים יש בכל מחלקה?
מי המנהל של מחלקת הנדסה?
הצג עובדים שגרים בתל אביב
אילו עובדים מרוויחים יותר מהממוצע הכללי?
```

---

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `401 Unauthorized` | Invalid API key | Create a new key at openrouter.ai/keys |
| `402 Payment Required` | No credits | Add credits at openrouter.ai/settings/credits |
| `429 Rate Limited` | Too many requests | Auto-handled by fallback in openrouter.py |
| `company.db not found` | DB not created yet | Run `python db.py` |
| `ModuleNotFoundError` | Missing library | Run `pip install requests flask tqdm keyring` |

---

*Built with Python 3.11 · SQLite · Flask · OpenRouter API · Gemini 2.5 Flash*
