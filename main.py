import sqlite3
import time
from tqdm import tqdm
from openrouter import send_message
from schema import SCHEMA
# sqlite3      = talks to the database (built into Python)
# openrouter   = our helper that talks to OpenRouter API
# send_message = sends a prompt, returns (text, model_used)
# schema       = shared database schema sent to the AI

steps = [
    "Opening database",
    "Getting your question",
    "Translating English → SQL",
    "Running SQL on database",
    "Showing results",
]

conn       = None
cursor     = None
question   = None
sql        = None
rows       = None
cols       = None
used_model = None

# ── System instruction for SQL generation ────────────────
SQL_SYSTEM = (
    "You are an expert SQLite SQL writer. "
    "Return ONLY the raw SQL query — nothing else. "
    "Do NOT repeat the question. Do NOT add explanations. "
    "Do NOT use markdown or backticks. "
    "Your entire response must be a single valid SQL statement."
)

for i, label in tqdm(enumerate(steps), total=len(steps), desc="Progress", ncols=60):
    time.sleep(0.4)

    if i == 0:
        # ── Step 1: validate key + open database ──────────
        from api_keys import get_api_key
        get_api_key()
        # raises a clear error if OPENROUTER_API_KEY is not set

        conn   = sqlite3.connect("company.db")
        cursor = conn.cursor()
        # opens the database file created by db.py

    elif i == 1:
        # ── Step 2: ask your question ─────────────────────
        print("\n")
        print("📋 Tables: departments | employees | employee_details")
        print("💡 You can ask about salaries, departments, managers, contacts...")
        print("─" * 60)
        question = input("💬 Ask in plain English: ").strip()

    elif i == 2:
        # ── Step 3: translate English → SQL ───────────────
        # SCHEMA imported from schema.py — covers all 3 tables
        prompt = f"""Database schema:
{SCHEMA}

Question: {question}"""

        sql, used_model = send_message(prompt, system=SQL_SYSTEM)
        # send_message tries MODELS in order, auto-falls back on 429
        # returns (sql_string, model_that_worked)

        # ── Clean up the response ──────────────────────
        # Remove markdown fences if the model added them anyway
        sql = sql.strip()
        if sql.startswith("```"):
            sql = sql.split("\n", 1)[-1]   # remove first line (```sql)
            sql = sql.rsplit("```", 1)[0]   # remove closing ```
        sql = sql.strip()
        # If the model echoed the question before the SQL, take only
        # the last SELECT/INSERT/UPDATE/DELETE block
        keywords = ("SELECT", "INSERT", "UPDATE", "DELETE", "WITH")
        for kw in keywords:
            idx = sql.upper().find(kw)
            if idx != -1:
                sql = sql[idx:]
                break

        print(f"\n   🤖 Generated SQL: {sql}")
        print(f"   📌 Model used:    {used_model}")

    elif i == 3:
        # ── Step 4: run the SQL on the database ───────────
        try:
            cursor.execute(sql)
            rows = cursor.fetchall()
            cols = [d[0] for d in cursor.description]

        except Exception as e:
            print(f"\n❌ SQL Error: {e}")
            break

    elif i == 4:
        # ── Step 5: print the results ─────────────────────
        print("\n")
        print("✅ RESULTS")
        print("─" * 60)

        if not rows:
            print("  ⚠️  No results found")
        else:
            print("  " + "  |  ".join(cols))
            print("─" * 60)
            for row in rows:
                print("  " + "  |  ".join(str(v) for v in row))
            print(f"\n  {len(rows)} row(s) returned")

        conn.close()

print("\n🎉 Done!\n")
