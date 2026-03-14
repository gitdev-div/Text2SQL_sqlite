import requests
from api_keys import get_api_key

# Lists all Gemini models available to you on OpenRouter

API_KEY = get_api_key()

url = "https://openrouter.ai/api/v1/models"

response = requests.get(
    url,
    headers={"Authorization": f"Bearer {API_KEY}"}
)

if response.status_code == 200:
    models = response.json().get("data", [])
    gemini_models = [m for m in models if "google" in m.get("id", "").lower()]

    print(f"\n✅ Found {len(gemini_models)} Google/Gemini models on OpenRouter:\n")
    for m in sorted(gemini_models, key=lambda x: x["id"]):
        print(f"  {m['id']}")
        if m.get("description"):
            print(f"    → {m['description'][:80]}")
    print()
else:
    print(f"❌ Error {response.status_code}: {response.text}")
