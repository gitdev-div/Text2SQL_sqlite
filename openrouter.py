import requests
import time
from api_keys import get_api_key, get_all_keys

# ── OpenRouter base URL ───────────────────────────────────
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# ── רשימת מודלים — PRIMARY + fallbacks ───────────────────
MODELS = [
    "google/gemini-2.5-flash",                   # PRIMARY   — Gemini 2.5 Flash stable
    "google/gemini-2.5-flash-preview-09-2025",   # fallback 1 — 2.5 Flash Preview checkpoint
    "google/gemini-2.0-flash-001",               # fallback 2
    "google/gemini-2.0-flash-lite-001",          # fallback 3
]


def _make_headers(api_key: str) -> dict:
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://localhost",
        "X-Title": "Text2SQL App",
    }


def send_message(message: str, system: str = None) -> tuple[str, str]:
    """
    שולח הודעה ל-OpenRouter ומחזיר (תשובה, שם_מודל).

    Fallback אוטומטי על:
      - 429  rate limit      → עובר למודל הבא
      - 400  model not found → עובר למודל הבא
      - 402  no credits      → עובר למפתח הבא ברשימה
      - 502/503 server down  → עובר למודל הבא
      - timeout              → עובר למודל הבא
    """
    all_keys = get_all_keys()
    if not all_keys:
        raise RuntimeError(
            "❌  לא נמצאו מפתחות ב-secrets.py\n"
            "    הוסף מפתח ל-API_KEYS או הגדר environment variable."
        )

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": message})

    # לולאה חיצונית — על מפתחות
    for key_index, api_key in enumerate(all_keys):

        key_label = f"key #{key_index + 1}"

        # לולאה פנימית — על מודלים
        for model in MODELS:
            try:
                payload = {
                    "model": model,
                    "messages": messages,
                    "max_tokens": 1000,
                }

                response = requests.post(
                    OPENROUTER_URL,
                    headers=_make_headers(api_key),
                    json=payload,
                    timeout=30,
                )

                # 429 — rate limit → נסה מודל הבא
                if response.status_code == 429:
                    print(f"   ⚠️  {model} ({key_label}) — rate limited, switching model...")
                    time.sleep(1)
                    continue

                # 402 — אין קרדיטים → עבור למפתח הבא (צא מלולאת המודלים)
                if response.status_code == 402:
                    print(f"   ⚠️  {key_label} — no credits (402), switching to next key...")
                    break   # יוצא מלולאת המודלים → עולה ללולאת המפתחות

                # 400 — מודל לא זמין → נסה מודל הבא
                if response.status_code == 400:
                    try:
                        msg = response.json().get("error", {}).get("message", "")
                    except Exception:
                        msg = ""
                    print(f"   ⚠️  {model} — unavailable (400: {msg}), switching model...")
                    continue

                # 502/503 — שרת למטה → נסה מודל הבא
                if response.status_code in (502, 503):
                    print(f"   ⚠️  {model} — server error ({response.status_code}), switching model...")
                    time.sleep(1)
                    continue

                # 401/403 — מפתח לא תקין → עבור למפתח הבא
                if response.status_code in (401, 403):
                    print(f"   ⚠️  {key_label} — invalid key ({response.status_code}), switching to next key...")
                    break

                response.raise_for_status()

                data = response.json()
                text = data["choices"][0]["message"]["content"].strip()
                return text, model

            except requests.exceptions.Timeout:
                print(f"   ⚠️  {model} ({key_label}) — timeout, switching model...")
                continue

            except requests.exceptions.RequestException as e:
                print(f"   ⚠️  {model} ({key_label}) — request error: {e}, switching model...")
                continue

    raise RuntimeError(
        f"❌  כל המפתחות והמודלים נכשלו.\n"
        f"    מפתחות שנוסו: {len(all_keys)}\n"
        f"    מודלים שנוסו: {MODELS}\n"
        f"    בדוק קרדיטים ב: https://openrouter.ai/settings/credits"
    )
