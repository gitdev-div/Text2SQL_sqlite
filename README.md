# Text2SQL — OpenRouter Edition

מערכת שמתרגמת שאלות בשפה חופשית לשאילתות SQL ומריצה אותן על מסד נתונים.  
משתמשת ב-**Gemini 2.5 Flash Preview** דרך **OpenRouter API**.

---

## 🚀 התחלה מהירה

### 1. התקן תלויות

```bash
pip install requests flask tqdm
```

### 2. הגדר API Key

קבל מפתח מ: https://openrouter.ai/keys

```bash
# Mac / Linux
export OPENROUTER_API_KEY="sk-or-v1-..."

# Windows PowerShell
$env:OPENROUTER_API_KEY = "sk-or-v1-..."

# Windows CMD
set OPENROUTER_API_KEY=sk-or-v1-...
```

> לחלופין, פתח את `secrets.py` והדבק את המפתח ב-`_HARDCODED_KEY` (לא מומלץ ב-git).

### 3. צור את הדאטהבייס

```bash
python db.py
```

יוצר את `company.db` עם **3 טבלאות** ו-**19 שורות** של נתונים.

### 4. הרץ

```bash
python main.py        # CLI מלא — שאלה ← SQL ← תוצאות
python web.py         # Web app בדפדפן (localhost:5000)
python app.py         # CLI עם DB בזיכרון (ללא קובץ)
python translate.py   # רק מתרגם שאלה ל-SQL (ללא הרצה)
python ai.py          # בדיקת חיבור ל-OpenRouter
python read.py        # מדפיס את כל 3 הטבלאות
python query.py       # הרצת SQL ידני
python list_models.py # רשימת מודלי Gemini זמינים ב-OpenRouter
```

---

## 📁 מבנה הקבצים

| קובץ | תפקיד | שונה? |
|---|---|---|
| `secrets.py` | ניהול API key מאובטח — קורא מ-environment variable | 🆕 חדש |
| `openrouter.py` | תקשורת עם OpenRouter, fallback אוטומטי בין מודלים | 🆕 חדש |
| `schema.py` | סכמת הDB המלאה — מקור האמת היחיד, מיובא לכל הקבצים | 🆕 חדש |
| `db.py` | יוצר `company.db` עם 3 טבלאות וקשרים (FK) | ✅ עודכן |
| `main.py` | CLI מלא: שאלה → SQL → תוצאות | ✅ עודכן |
| `web.py` | Flask web app עם UI בדפדפן | ✅ עודכן |
| `app.py` | CLI עם in-memory DB (ללא קובץ) | ✅ עודכן |
| `translate.py` | תרגום שאלה ל-SQL בלבד, ללא הרצה | ✅ עודכן |
| `read.py` | מדפיס את כל 3 הטבלאות | ✅ עודכן |
| `query.py` | הרצת SQL ידני עם הצגת שמות הטבלאות | ✅ עודכן |
| `ai.py` | בדיקת חיבור ל-OpenRouter | ✅ עודכן |
| `list_models.py` | רשימת מודלי Gemini זמינים | ✅ עודכן |
| `.gitignore` | מגן מפני העלאת API keys ל-git | 🆕 חדש |

---

## 🗄️ מבנה הדאטהבייס — 3 טבלאות

```
departments                    employees                      employee_details
──────────────────             ──────────────────────         ────────────────────────────
id_department  PK ◄──────────  dept_id         FK            employee_id  PK FK → employees.id
city_work                      id              PK  ◄───────── first_name
manager_name                   name                           last_name
secretary_name                 dept                           address
work_address                   salary                         phone
num_employees                  hire_year                      city
                                                              email
                                                              birth_date
                                                              start_date
                                                              id_department  FK → departments
```

### טבלה 1 — `departments`

| עמודה | סוג | תיאור | דוגמה |
|---|---|---|---|
| `id_department` | INTEGER PK | מספר מחלקה ייחודי | `1` |
| `city_work` | TEXT | עיר משרד המחלקה | `'Tel Aviv'` |
| `manager_name` | TEXT | שם מנהל המחלקה | `'Rachel Cohen'` |
| `secretary_name` | TEXT | שם המזכירה (אופציונלי) | `'Dana Levi'` |
| `work_address` | TEXT | כתובת משרד המחלקה | `'Rothschild Blvd 22'` |
| `num_employees` | INTEGER | מספר עובדים במחלקה | `4` |

### טבלה 2 — `employees`

| עמודה | סוג | תיאור | דוגמה |
|---|---|---|---|
| `id` | INTEGER PK | מספר עובד ייחודי | `1` |
| `name` | TEXT | שם פרטי | `'Alice'` |
| `dept` | TEXT | שם מחלקה | `'Engineering'` |
| `salary` | REAL | משכורת חודשית בדולר | `95000.0` |
| `hire_year` | INTEGER | שנת תחילת עבודה | `2019` |
| `dept_id` | INTEGER FK | קישור ל-`departments.id_department` | `1` |

> ערכים אפשריים ב-`dept`: `'Engineering'`, `'Marketing'`, `'HR'`

### טבלה 3 — `employee_details`

| עמודה | סוג | תיאור | דוגמה |
|---|---|---|---|
| `employee_id` | INTEGER PK FK | אותו ID כמו `employees.id` | `1` |
| `first_name` | TEXT | שם פרטי | `'Alice'` |
| `last_name` | TEXT | שם משפחה | `'Green'` |
| `address` | TEXT | כתובת בית | `'Herzl St 14'` |
| `phone` | TEXT | טלפון (טקסט לתמיכה בפורמטים) | `'050-1111111'` |
| `city` | TEXT | עיר מגורים | `'Tel Aviv'` |
| `email` | TEXT | כתובת מייל | `'alice@company.com'` |
| `birth_date` | TEXT | תאריך לידה בפורמט YYYY-MM-DD | `'1990-03-15'` |
| `start_date` | TEXT | תאריך תחילת עבודה בפורמט YYYY-MM-DD | `'2019-06-01'` |
| `id_department` | INTEGER FK | קישור ל-`departments.id_department` | `1` |

### קשרים (Foreign Keys)

| FK | מפנה ל | מה קורה במחיקה |
|---|---|---|
| `employees.dept_id` | `departments.id_department` | `SET NULL` — עובד נשאר, dept_id מתאפס |
| `employee_details.employee_id` | `employees.id` | `CASCADE` — פרטים נמחקים אוטומטית |
| `employee_details.id_department` | `departments.id_department` | `SET NULL` — שורה נשארת |

---

## 🤖 מודלים — Auto Fallback

| סדר | מודל | תפקיד |
|---|---|---|
| 1 | `google/gemini-2.5-flash-preview` | ראשי |
| 2 | `google/gemini-2.0-flash-001` | גיבוי 1 |
| 3 | `google/gemini-flash-1.5` | גיבוי 2 |
| 4 | `google/gemini-2.0-flash-lite-001` | גיבוי 3 |

אם מודל מחזיר שגיאת `429` (rate limit) — עובר אוטומטית לבא בתור.  
כל ההגדרה נמצאת ב-`openrouter.py`.

---

## 💡 דוגמאות לשאלות

```
show all engineers
who earns the most?
average salary per department
show employees who live in Tel Aviv
who is the manager of the Engineering department?
show full name and email of all HR employees
which employees were hired before 2019?
```

---

## 🔐 אבטחת API Key

שלוש דרכים להגדיר את המפתח (מהמאובטחת לפחות):

**1. Environment variable — מומלץ**
```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
```

**2. קובץ `.env` — נוח לפיתוח מקומי**
```
OPENROUTER_API_KEY=sk-or-v1-...
```
דורש: `pip install python-dotenv` ו-uncomment של 2 שורות ב-`secrets.py`

**3. Hardcode ב-`secrets.py` — לבדיקות מהירות בלבד**
```python
_HARDCODED_KEY = "sk-or-v1-..."
```
> ⚠️ אל תעלה לגיט! ודא ש-`secrets.py` מופיע ב-`.gitignore`
