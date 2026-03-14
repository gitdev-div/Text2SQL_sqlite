import time
from tqdm import tqdm
from openrouter import send_message, MODELS
# openrouter = our helper file that talks to OpenRouter API
# send_message = sends a prompt, returns (text, model_used)
# MODELS       = the fallback model list

steps = [
    "Loading API key from secrets",
    "Sending a test message",
    "Printing the response",
]

response_text = None
used_model    = None

for i, label in tqdm(enumerate(steps), total=len(steps), desc="Progress", ncols=60):
    time.sleep(0.4)

    if i == 0:
        # ── Load key (will raise a clear error if missing) ─
        from api_keys import get_api_key
        get_api_key()
        # if the key is missing, stops here with a helpful message
        # if found → continues silently

    elif i == 1:
        # ── Send test message with auto fallback ──────────
        print(f"\n   🔄 Trying primary model: {MODELS[0]}...")
        response_text, used_model = send_message("Say hello in one sentence")
        # send_message() tries each model in MODELS list
        # if one hits rate limit → automatically tries the next
        # returns (text, which_model_worked)

    elif i == 2:
        # ── Print the response ────────────────────────────
        print("\n")
        print(f"🤖 Model says: {response_text}")
        print(f"📌 Model used: {used_model}")

print("\n✅ OpenRouter + Gemini is connected and working!\n")
