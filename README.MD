# Toolbox

Private Flask toolbox for me and friends: a small password-gated dashboard with useful tools (calculator, unit converter, etc).

## Features
- Password-gated access (hashed access code)
- CSRF protection (Flask-WTF)
- Rate limiting (Flask-Limiter)
- Tools:
  - Unit Converter (categorized units + IU conversions by substance)
  - Calculator (basic + advanced math + graphing)

## Tech Stack
- Python + Flask
- Flask-WTF (CSRF)
- Flask-Limiter (rate limiting)
- Docker (recommended)
- Planned deployment: GCP (Cloud Run)

---

## Project Structure (high level)
app/
auth/
tools/
static/
templates/
config.py
extensions.py
Dockerfile
requirements.txt
.env.example

---

## Setup (Local Dev)

### 1) Create venv + install deps
```bash
python -m venv .venv

# Windows (Git Bash)
source .venv/Scripts/activate

# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env (set SECRET_KEY &  ACCESS_CODE_HASH)

flask run
