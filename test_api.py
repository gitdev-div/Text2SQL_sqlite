import requests
import json
from api_keys import get_api_key, get_all_keys

# ── מבחן API עם Streaming ────────────────────────────────
# בודק:
#   1. שכל המפתחות ב-secrets.py טעונים
#   2. שהמודל עובד עם streaming
#   3. מציג reasoning tokens מה-chunk האחרון
# ─────────────────────────────────────────────────────────

MODEL    = "google/gemini-2.5-flash"
QUESTION = "How many r's are in the word 'strawberry'?"

# ── הצג את כל המפתחות שנטענו ─────────────────────────────
all_keys = get_all_keys()
print(f"🔑 Keys loaded: {len(all_keys)} מפתח/ות")
for i, key in enumerate(all_keys, 1):
    print(f"   key #{i}: {key[:16]}...")   # מציג רק 16 תווים לאבטחה

API_KEY = all_keys[0]   # משתמש במפתח הראשון לבדיקה

print(f"🤖 Model:    {MODEL}")
print(f"💬 Question: {QUESTION}")
print("─" * 55)
print("📡 Streaming response:\n")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://localhost",
    "X-Title": "Text2SQL App",
}

payload = {
    "model":      MODEL,
    "stream":     True,    # streaming מופעל
    "max_tokens": 512,     # מגביל אורך → חוסך קרדיטים
    "messages": [
        {"role": "user", "content": QUESTION}
    ],
}

try:
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers=headers,
        json=payload,
        stream=True,
        timeout=30,
    )

    # ── טיפול בשגיאות לפני קריאת הstream ────────────
    if response.status_code == 402:
        print("❌ Error 402 — אין קרדיטים למפתח זה")
        print(f"   הוסף קרדיטים: https://openrouter.ai/settings/credits")
        if len(all_keys) > 1:
            print(f"   💡 יש לך {len(all_keys)} מפתחות — נסה להוסיף קרדיטים למפתח #1")
        exit(1)

    if response.status_code == 401:
        print("❌ Error 401 — מפתח לא תקין")
        print(f"   בדוק את המפתח ב-secrets.py")
        exit(1)

    if response.status_code == 400:
        try:
            msg = response.json().get("error", {}).get("message", "")
        except Exception:
            msg = response.text
        print(f"❌ Error 400 — {msg}")
        print(f"   ייתכן שהמודל '{MODEL}' לא זמין. בדוק ב-https://openrouter.ai/models")
        exit(1)

    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: {response.text}")
        exit(1)

    # ── קרא chunk אחר chunk ───────────────────────────
    full_response    = ""
    reasoning_tokens = None

    for line in response.iter_lines():
        if not line:
            continue

        decoded = line.decode("utf-8")

        if decoded == "data: [DONE]":
            break

        if not decoded.startswith("data: "):
            continue

        try:
            chunk = json.loads(decoded[len("data: "):])
        except json.JSONDecodeError:
            continue

        # תוכן טקסט
        choices = chunk.get("choices", [])
        content = choices[0].get("delta", {}).get("content") if choices else None
        if content:
            full_response += content
            print(content, end="", flush=True)

        # usage — מגיע ב-chunk האחרון
        usage = chunk.get("usage")
        if usage:
            reasoning_tokens = usage.get("reasoningTokens") or usage.get("reasoning_tokens")

    # ── סיכום ─────────────────────────────────────────
    print("\n")
    print("─" * 55)
    print(f"✅ Done!")
    print(f"📊 Response length: {len(full_response)} chars")
    print(f"🤖 Model used: {MODEL}")

    if reasoning_tokens is not None:
        print(f"🧠 Reasoning tokens: {reasoning_tokens}")
    else:
        print(f"🧠 Reasoning tokens: not reported by this model")

except requests.exceptions.ConnectionError:
    print("❌ Connection error — בדוק את החיבור לאינטרנט")
except requests.exceptions.Timeout:
    print("❌ Timeout — המודל לקח יותר מדי זמן")
except KeyboardInterrupt:
    print("\n⚠️  Interrupted by user")
