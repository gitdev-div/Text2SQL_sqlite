from flask import Flask, render_template, request
import sqlite3
from openrouter import send_message, MODELS
from schema import SCHEMA
from api_keys import get_api_key

# ── Validate API key at startup — fail fast ───────────────
get_api_key()

# ── System instructions ───────────────────────────────────
SQL_SYSTEM = (
    "You are an expert SQLite SQL writer. "
    "Return ONLY the raw SQL query — nothing else. "
    "Do NOT repeat the question. Do NOT add explanations. "
    "Do NOT use markdown or backticks. "
    "Your entire response must be a single valid SQL statement. "
    "IMPORTANT rules: "
    "1. When finding rows that share a value with others, always use WHERE col IN (SELECT col FROM table GROUP BY col HAVING COUNT(*) > 1). "
    "2. Never use GROUP BY on a column while SELECTing a different non-aggregated column. "
    "3. Always JOIN employee_details to get first_name and last_name. "
    "4. Never use SELECT name — always use ed.first_name || ' ' || ed.last_name AS full_name."
)

# Answer system — dynamic based on language choice
ANSWER_SYSTEM_EN = (
    "You answer questions about database results in plain, friendly English. "
    "Be concise — 1 to 3 sentences. "
    "Never mention SQL, databases, or technical terms."
)

ANSWER_SYSTEM_HE = (
    "אתה עוזר ידידותי שעונה בעברית טבעית ושוטפת, כמו שאדם היה מדבר. "
    "ענה בקצרה — משפט אחד עד שלושה. "
    "השתמש בשפה יומיומית וברורה. "
    "לדוגמה: במקום 'העובד עם השכר הגבוה ביותר הוא הנרי' — אמור 'הנרי מרוויח הכי הרבה, עם משכורת של 112,000 דולר'. "
    "כלול מספרים ופרטים רלוונטיים בתשובה. "
    "אל תזכיר מסדי נתונים, SQL, או מונחים טכניים."
)

# ── Create Flask app ──────────────────────────────────────
app = Flask(__name__)

# ── Homepage ──────────────────────────────────────────────
@app.route("/", methods=["GET", "POST"])
def home():
    question   = ""
    sql        = None
    answer     = None
    used_model = None
    error      = None
    lang       = "en"   # default language

    if request.method == "POST":
        question = request.form["question"].strip()
        lang     = request.form.get("lang", "en")   # 'en' or 'he'

        if question:
            try:
                # ── Step 1: translate question → SQL ──────
                sql_prompt = f"""Database schema:
{SCHEMA}

Question: {question}"""

                sql, used_model = send_message(sql_prompt, system=SQL_SYSTEM)

                # ── Clean SQL output ───────────────────────
                sql = sql.strip()
                if sql.startswith("```"):
                    sql = sql.split("\n", 1)[-1]
                    sql = sql.rsplit("```", 1)[0]
                sql = sql.strip()
                for kw in ("SELECT", "INSERT", "UPDATE", "DELETE", "WITH"):
                    idx = sql.upper().find(kw)
                    if idx != -1:
                        sql = sql[idx:]
                        break

                # ── Step 2: run SQL on the database ───────
                conn   = sqlite3.connect("company.db")
                cursor = conn.cursor()
                cursor.execute(sql)
                rows = cursor.fetchall()
                cols = [d[0] for d in cursor.description]
                conn.close()

                # ── Step 3: explain results in chosen language
                answer_system = ANSWER_SYSTEM_HE if lang == "he" else ANSWER_SYSTEM_EN
                answer_prompt = (
                    f'A user asked: "{question}"\n\n'
                    f"The database returned:\n"
                    f"Columns: {cols}\n"
                    f"Rows: {rows}"
                )
                answer, used_model = send_message(
                    answer_prompt, system=answer_system
                )

            except Exception as e:
                error = str(e)

    return render_template("index.html",
        question      = question,
        sql           = sql,
        answer        = answer,
        error         = error,
        used_model    = used_model,
        primary_model = MODELS[0],
        lang          = lang,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
