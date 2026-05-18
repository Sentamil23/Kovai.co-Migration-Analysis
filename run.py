"""
run.py — Start DocMigrate v3
    python run.py
Open http://localhost:5000
"""

import sys

REQUIRED = {"flask":"Flask","docx":"python-docx","fitz":"PyMuPDF",
            "mammoth":"mammoth","requests":"requests","werkzeug":"Werkzeug"}
missing = []
for pkg, pip_name in REQUIRED.items():
    try: __import__(pkg)
    except ImportError: missing.append(f"pip install {pip_name}")

try:
    from google import genai
except ImportError:
    missing.append("pip install google-genai")

if missing:
    print("❌  Missing packages. Install them:")
    for m in missing: print(f"     {m}")
    sys.exit(1)

import config
from app import create_app

flask_app = create_app()

if __name__ == "__main__":
    has_key = bool(config.GOOGLE_API_KEY)
    print()
    print("╔═══════════════════════════════════════════════╗")
    print("║        DocMigrate v3 — Migration Tool         ║")
    print("╠═══════════════════════════════════════════════╣")
    print(f"║  URL    : http://{config.HOST}:{config.PORT}                ║")
    print(f"║  AI     : {'✅ Google Gemini ready       ' if has_key else '⚠️  No key — heuristic mode    '}  ║")
    print(f"║  Model  : {config.GEMINI_MODEL:<32}║")
    print("╚═══════════════════════════════════════════════╝")
    if not has_key:
        print("\n  Tip: export GOOGLE_API_KEY=AIza... for AI analysis\n")
    flask_app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
