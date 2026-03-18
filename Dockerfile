# ── Base image ───────────────────────────────────────────
FROM python:3.11-slim

# ── Set working directory ─────────────────────────────────
WORKDIR /app

# ── Install dependencies first (cached layer) ────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy project files ────────────────────────────────────
COPY . .

# ── Create the database automatically on build ───────────
RUN python db.py

# ── Expose Flask port ─────────────────────────────────────
EXPOSE 5000

# ── Start the web app ─────────────────────────────────────
CMD ["python", "web.py"]
