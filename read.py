import sqlite3
import time
from tqdm import tqdm
# Reads all 3 tables from company.db and prints them

steps = [
    "Opening database",
    "Reading departments table",
    "Reading employees table",
    "Reading employee_details table",
    "Closing connection",
]

conn = None

for i, label in tqdm(enumerate(steps), total=len(steps), desc="Progress", ncols=60):
    time.sleep(0.4)

    if i == 0:
        conn   = sqlite3.connect("company.db")
        cursor = conn.cursor()

    elif i == 1:
        # ── Print departments ─────────────────────────────
        cursor.execute("SELECT * FROM departments")
        rows = cursor.fetchall()
        cols = [d[0] for d in cursor.description]
        print("\n")
        print("━" * 70)
        print("  TABLE: departments")
        print("━" * 70)
        print("  " + "  |  ".join(cols))
        print("─" * 70)
        for row in rows:
            print("  " + "  |  ".join(str(v) for v in row))
        print(f"  {len(rows)} row(s)")

    elif i == 2:
        # ── Print employees ───────────────────────────────
        cursor.execute("SELECT * FROM employees")
        rows = cursor.fetchall()
        cols = [d[0] for d in cursor.description]
        print("\n")
        print("━" * 70)
        print("  TABLE: employees")
        print("━" * 70)
        print("  " + "  |  ".join(cols))
        print("─" * 70)
        for row in rows:
            print("  " + "  |  ".join(str(v) for v in row))
        print(f"  {len(rows)} row(s)")

    elif i == 3:
        # ── Print employee_details ────────────────────────
        cursor.execute("SELECT * FROM employee_details")
        rows = cursor.fetchall()
        cols = [d[0] for d in cursor.description]
        print("\n")
        print("━" * 70)
        print("  TABLE: employee_details")
        print("━" * 70)
        print("  " + "  |  ".join(cols))
        print("─" * 70)
        for row in rows:
            print("  " + "  |  ".join(str(v) for v in row))
        print(f"  {len(rows)} row(s)")

    elif i == 4:
        conn.close()

print("\n✅ Done!\n")
