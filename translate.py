import time
from tqdm import tqdm
from openrouter import send_message
from schema import SCHEMA
# openrouter   = our helper that talks to OpenRouter API
# send_message = sends a prompt, returns (text, model_used)
# schema       = shared database schema sent to the AI

steps = [
    "Loading API key",
    "Getting your question",
    "Translating to SQL",
    "Showing the result",
]

question   = None
sql        = None
used_model = None

# ── System instruction sent to the model ─────────────────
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
        # ── Validate key exists before doing anything ──────
        from api_keys import get_api_key
        get_api_key()

    elif i == 1:
        # ── Ask the user a question ───────────────────────
        print("\n")
        print("📋 Tables: departments | employees | employee_details")
        print("💡 You can ask about salaries, departments, managers, contacts...")
        print("─" * 60)
        question = input("💬 Ask in plain English: ").strip()

    elif i == 2:
        # ── Build prompt and translate ────────────────────
        # SCHEMA imported from schema.py — covers all 3 tables
        prompt = f"""Database schema:
{SCHEMA}

Question: {question}"""

        sql, used_model = send_message(prompt, system=SQL_SYSTEM)
        # send_message(prompt, system=...) sends both parts to the model
        # system = standing instruction (be an SQL expert)
        # prompt = the actual schema + question for this request

    elif i == 3:
        # ── Show the results ──────────────────────────────
        print("\n")
        print("📝 Your question:")
        print(f"   {question}")
        print("\n🤖 Generated SQL:")
        print(f"   {sql}")
        print(f"\n📌 Model used: {used_model}")

print("\n✅ Translation complete!\n")
