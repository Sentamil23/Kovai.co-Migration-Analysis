"""
config.py — Central configuration for DocMigrate v3
Run directly to verify your environment:
    python config.py
"""

import os
import sys

# ── Load .env file automatically if it exists ─────────────────────────────────
# EASIEST WAY TO SET API KEY:
#   1. Copy .env.example  →  rename it to  .env
#   2. Open .env and paste your Google API key
#   3. Save — done. No terminal commands needed.
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
except ImportError:
    pass  # python-dotenv not installed — use terminal env vars instead

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR   = os.path.join(BASE_DIR, "static", "uploads")
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")

MAX_UPLOAD_BYTES   = 200 * 1024 * 1024   # 200 MB
ALLOWED_EXTENSIONS = {"docx", "pdf", "zip"}

# ── Google Gemini AI ──────────────────────────────────────────────────────────
# Set via .env file OR terminal env var — NEVER hardcode your key here
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
# gemini-2.0-flash works with google-genai v2.x SDK (free tier, fast)
GEMINI_MODEL   = "gemini-2.0-flash"
AI_TIMEOUT_SEC = 45

# ── Document360 ───────────────────────────────────────────────────────────────
D360_API_URL = "https://apihub.document360.io/v2/articles"

# ── Server ────────────────────────────────────────────────────────────────────
HOST  = "127.0.0.1"
PORT  = 5000
DEBUG = True


def ensure_dirs():
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(TEMPLATE_DIR, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


if __name__ == "__main__":
    ensure_dirs()
    print("=" * 60)
    print("  DocMigrate v3 — Environment Check")
    print("=" * 60)

    pv = sys.version_info
    print(f"  Python          : {pv.major}.{pv.minor}.{pv.micro}  {'✅' if pv >= (3,8) else '❌ need 3.8+'}")

    # Check dotenv
    try:
        from dotenv import load_dotenv
        env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        if os.path.isfile(env_file):
            print(f"  .env file       : ✅ found and loaded")
        else:
            print(f"  .env file       : ℹ  not found (create one from .env.example)")
    except ImportError:
        print(f"  python-dotenv   : ℹ  not installed (run: pip install python-dotenv)")

    # Check google-genai SDK version
    google_ok = False
    try:
        from google import genai
        import importlib.metadata
        sdk_ver = importlib.metadata.version("google-genai")
        print(f"  google-genai    : ✅ installed (v{sdk_ver})")
        google_ok = True
    except ImportError:
        print(f"  google-genai    : ❌ MISSING  →  pip install google-genai")

    packages = {
        "flask":    "Flask",
        "docx":     "python-docx",
        "fitz":     "PyMuPDF",
        "mammoth":  "mammoth",
        "requests": "requests",
        "werkzeug": "Werkzeug",
    }
    all_ok = google_ok
    for imp, pip_name in packages.items():
        try:
            __import__(imp)
            print(f"  {pip_name:<18}: ✅ installed")
        except ImportError:
            print(f"  {pip_name:<18}: ❌ MISSING  →  pip install {pip_name}")
            all_ok = False

    has_key = bool(GOOGLE_API_KEY)
    print(f"  GOOGLE_API_KEY  : {'✅ set — Gemini AI enabled' if has_key else '⚠️  not set — heuristic mode only'}")
    print(f"  Gemini model    : {GEMINI_MODEL}")
    ensure_dirs()
    print(f"  Upload dir      : ✅ {UPLOAD_DIR}")
    print("=" * 60)
    if all_ok:
        print("  ✅  Ready. Run:  python run.py")
    else:
        print("  ❌  Install missing packages first.")
    print("=" * 60)
