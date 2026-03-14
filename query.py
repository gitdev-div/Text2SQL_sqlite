import sqlite3
import time
from tqdm import tqdm
# Lets you type any SQL query manually against company.db (all 3 tables)

steps = [
    "Opening database",
    "Getting your SQL query",
    "Running your SQL",
    "Printing results",
    "Closing connection",
]

conn  = None
rows  = None
cols  = None
sql   = None

for i, label in tqdm(enumerate(steps), total=len(steps), desc="Progress", ncols=60):
    time.sleep(0.4)

    if i == 0:
        conn   = sqlite3.connect("company.db")
        cursor = conn.cursor()

    elif i == 1:
        # ── Show available tables before asking ───────────
        print("\n")
        print("📋 Available tables:")
        print("   departments      — id_department, city_work, manager_name, secretary_name, work_address, num_employees")
        print("   employees        — id, name, dept, salary, hire_year, dept_id")
        print("   employee_details — employee_id, first_name, last_name, address, phone, city, email, birth_date, start_date, id_department")
        print()
        print("💡 Example queries:")
        print("   SELECT * FROM departments")
        print("   SELECT e.name, ed.last_name, d.city_work FROM employees e")
        print("     JOIN employee_details ed ON e.id = ed.employee_id")
        print("     JOIN departments d ON e.dept_id = d.id_department")
        print("─" * 70)
        sql = input("💬 Type your SQL query: ").strip()

    elif i == 2:
        # ── Run the SQL ───────────────────────────────────
        try:
            cursor.execute(sql)
            rows = cursor.fetchall()
            cols = [d[0] for d in cursor.description]

        except Exception as e:
            print(f"\n❌ SQL Error: {e}")
            print("💡 Check your query and try again")
            break

    elif i == 3:
        # ── Print the results ─────────────────────────────
        print("\n")
        if not rows:
            print("⚠️  No results found")
        else:
            print("  " + "  |  ".join(cols))
            print("─" * 70)
            for row in rows:
                print("  " + "  |  ".join(str(v) for v in row))
            print(f"\n✅ {len(rows)} row(s) returned")

    elif i == 4:
        conn.close()

print("\n✅ Done!\n")
