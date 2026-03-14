import os

# ═══════════════════════════════════════════════════════════
#  secrets.py — ניהול מפתחות API
#
#  🔐 אסטרטגיית אבטחה: Windows Credential Manager
#  ─────────────────────────────────────────────────────────
#  המפתח מאוחסן מוצפן בכספת של Windows.
#  לא קיים בשום קובץ טקסט, לא ב-.env, לא בקוד.
#  גם אם מישהו פורץ לתיקיית הפרויקט — לא מוצא כלום.
#
#  ── הגדרה ראשונית (פעם אחת בלבד) ────────────────────────
#
#  1. פתח PowerShell והרץ:
#       pip install keyring
#
#  2. שמור את המפתח בכספת:
#       python -c "import keyring; keyring.set_password('openrouter', 'api_key', 'sk-or-v1-...')"
#
#  3. בדוק שנשמר:
#       python -c "import keyring; print(keyring.get_password('openrouter', 'api_key'))"
#
#  ── כדי למחוק את המפתח בעתיד ─────────────────────────────
#       python -c "import keyring; keyring.delete_password('openrouter', 'api_key')"
#
#  ── לראות ידנית ב-Windows ────────────────────────────────
#       התחל ← חפש "Credential Manager" ← Windows Credentials
#       תמצא שם את openrouter/api_key
# ═══════════════════════════════════════════════════════════


def _load_from_keyring() -> str:
    """מנסה לטעון את המפתח מ-Windows Credential Manager."""
    try:
        import keyring
        key = keyring.get_password("openrouter", "api_key")
        return key.strip() if key else ""
    except ImportError:
        return ""   # keyring לא מותקן
    except Exception:
        return ""   # כל שגיאה אחרת


def get_api_key() -> str:
    """
    מחזיר את המפתח.
    סדר בדיקה:
      1. Windows Credential Manager  ← עיקרי, הכי מאובטח
      2. Environment variable        ← גיבוי (CI/CD, שרת)
    """
    # 1. Credential Manager
    key = _load_from_keyring()
    if key:
        return key

    # 2. Environment variable (גיבוי)
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if key:
        return key

    # לא נמצא — הוראות ברורות
    raise ValueError(
        "\n\n❌  OpenRouter API key not found!\n"
        "\n"
        "   הרץ פעם אחת בPowerShell:\n"
        "   pip install keyring\n"
        "   python -c \"import keyring; keyring.set_password('openrouter', 'api_key', 'sk-or-v1-...')\"\n"
        "\n"
        "   קבל מפתח ב: https://openrouter.ai/keys\n"
    )


def get_all_keys() -> list[str]:
    """
    מחזיר רשימה של כל המפתחות הזמינים.
    openrouter.py משתמש בזה לfallback בין מפתחות.
    """
    keys = []

    key = _load_from_keyring()
    if key:
        keys.append(key)

    env_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if env_key and env_key not in keys:
        keys.append(env_key)

    return keys
