# DocMigrate v3 — Document Analysis & Migration Readiness Tool

> A professional, locally-hosted web application that analyses Word and PDF documents
> for migration readiness into **Document360**, powered by **Google Gemini AI**.

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Project Structure](#project-structure)
4. [Requirements](#requirements)
5. [Installation](#installation)
6. [Configuration](#configuration)
7. [Running the Application](#running-the-application)
8. [Running Each File Independently](#running-each-file-independently)
9. [How to Use the Website](#how-to-use-the-website)
10. [API Reference](#api-reference)
11. [Output Format](#output-format)
12. [Document360 Setup](#document360-setup)
13. [Google Gemini AI Setup](#google-gemini-ai-setup)
14. [Troubleshooting](#troubleshooting)
15. [Bug Fixes & Changelog](#bug-fixes--changelog)
16. [Dependencies](#dependencies)

---

## Overview

DocMigrate is a locally-hosted Flask web application designed for **Migration Specialists**
who need to audit, analyse, and prepare documentation for migration into knowledge base
platforms like Document360.

It accepts Word documents (`.docx`), PDF files (`.pdf`), and ZIP archives containing
multiple documents. For each file it:

- Parses structure (headings, paragraphs, tables, images, list items)
- Calculates key metrics (word count, pages, avg words per paragraph, etc.)
- Uses Google Gemini AI to assess readability, content clarity, structural quality,
  and migration readiness
- Converts DOCX files to clean HTML using Mammoth
- Provides actionable recommendations for improving content before migration
- Allows direct import into Document360 via their REST API

---

## Features

| Feature | Description |
|---|---|
| Multiple file upload | Select and queue any number of `.docx` and `.pdf` files |
| ZIP archive support | Upload a `.zip` — all documents inside are extracted and processed |
| Google Gemini AI | AI-powered analysis of content complexity, readability, and migration score |
| Heuristic fallback | Works without an API key using structural scoring |
| HTML Preview | Live rendered preview of DOCX → HTML conversion |
| Download JSON report | Export full analysis as structured JSON |
| Download HTML | Export the converted document as a standalone HTML file |
| Document360 import | Push converted HTML directly to Document360 via API |
| Professional light UI | Clean enterprise design with Inter font |
| Fully modular Python | Every Python file runs independently for testing |

---

## Project Structure

```
docmigrate_v3/
│
├── run.py                        ← Entry point. Run this to start the server.
├── app.py                        ← Flask application factory
├── config.py                     ← All configuration and environment variables
│
├── parsers/
│   ├── __init__.py
│   ├── docx_parser.py            ← Parses .docx files (python-docx + mammoth)
│   └── pdf_parser.py             ← Parses .pdf files (PyMuPDF)
│
├── analyzer/
│   ├── __init__.py
│   └── ai_analyzer.py            ← Google Gemini AI analysis + heuristic fallback
│
├── routes/
│   ├── __init__.py
│   ├── analyze_route.py          ← POST /analyze endpoint (multi-file + zip)
│   └── document360_route.py      ← POST /document360/import endpoint
│
├── templates/
│   └── index.html                ← Complete frontend (HTML + CSS + JS)
│
└── static/
    └── uploads/                  ← Temporary upload directory (auto-created)
```

---

## Requirements

- **Python** 3.8 or higher
- **pip** (Python package installer)
- Internet connection (for Google Fonts in UI and Gemini API calls)
- A **Google API Key** from Google AI Studio (optional — heuristic mode works without it)

---

## Installation

### Step 1 — Clone or download the project

Place the `docmigrate_v3` folder anywhere on your machine.

### Step 2 — Install Python dependencies

Open a terminal in the project folder and run:

```bash
pip install flask python-docx PyMuPDF mammoth requests google-genai
```

Or install from a requirements file (if provided):

```bash
pip install -r requirements.txt
```

**Required packages:**

| Package | Version | Purpose |
|---|---|---|
| flask | ≥ 2.0 | Web framework |
| python-docx | ≥ 0.8 | Parse .docx structure |
| PyMuPDF | ≥ 1.21 | Parse .pdf text, headings, images |
| mammoth | ≥ 1.5 | Convert .docx to clean HTML |
| requests | ≥ 2.28 | HTTP calls to Document360 API |
| google-genai | ≥ 0.5 | Google Gemini AI analysis |
| Werkzeug | auto (Flask dep) | Secure file upload handling |

### Step 3 — Verify installation

```bash
python config.py
```

Expected output:
```
==========================================================
  DocMigrate v3 — Environment Check
==========================================================
  Python          : 3.x.x  ✅
  google-genai    : ✅ installed
  Flask           : ✅ installed
  python-docx     : ✅ installed
  PyMuPDF         : ✅ installed
  mammoth         : ✅ installed
  requests        : ✅ installed
  Werkzeug        : ✅ installed
  GOOGLE_API_KEY  : ✅ set   (or ⚠️ not set)
  Upload dir      : ✅ /path/to/static/uploads
==========================================================
  ✅  Ready. Run:  python run.py
==========================================================
```

---

## Configuration

All settings are in `config.py`. The key ones are:

| Variable | Default | Description |
|---|---|---|
| `GOOGLE_API_KEY` | `""` | Your Google AI Studio API key |
| `GEMINI_MODEL` | `gemini-1.5-flash` | Gemini model to use |
| `PORT` | `5000` | Local server port |
| `HOST` | `127.0.0.1` | Local server host |
| `MAX_UPLOAD_BYTES` | `200 MB` | Maximum total upload size |
| `D360_API_URL` | Document360 endpoint | Document360 REST API URL |

### Setting environment variables

**macOS / Linux:**
```bash
export GOOGLE_API_KEY=AIzaSy...your-key-here
```

**Windows Command Prompt:**
```cmd
set GOOGLE_API_KEY=AIzaSy...your-key-here
```

**Windows PowerShell:**
```powershell
$env:GOOGLE_API_KEY="AIzaSy...your-key-here"
```

> **Note:** Without a Google API key, the tool uses **heuristic mode** — it still analyses
> and scores documents based on structural metrics (word count, heading count, paragraph
> balance, etc.) but cannot perform deep AI analysis.

---

## Running the Application

```bash
python run.py
```

Then open your browser at:

```
http://localhost:5000
```

You should see the DocMigrate welcome screen with the upload zone.

**Startup output:**
```
╔═══════════════════════════════════════════════╗
║        DocMigrate v3 — Migration Tool         ║
╠═══════════════════════════════════════════════╣
║  URL    : http://127.0.0.1:5000               ║
║  AI     : ✅ Google Gemini ready               ║
║  Model  : gemini-1.5-flash                    ║
╚═══════════════════════════════════════════════╝
```

---

## Running Each File Independently

Every Python file in the project can be run directly for testing and debugging.

### `config.py` — Environment check
```bash
python config.py
```
Checks all installed packages, API key, and upload directory.

---

### `parsers/docx_parser.py` — DOCX parser
```bash
# Built-in smoke test (no file needed)
python parsers/docx_parser.py

# Parse your own file
python parsers/docx_parser.py path/to/your/document.docx
```
Prints a JSON object with metrics, headings, and HTML conversion details.

---

### `parsers/pdf_parser.py` — PDF parser
```bash
# Built-in smoke test
python parsers/pdf_parser.py

# Parse your own file
python parsers/pdf_parser.py path/to/your/document.pdf
```
Prints a JSON object with metrics, headings, and HTML content.

---

### `analyzer/ai_analyzer.py` — AI analysis
```bash
python analyzer/ai_analyzer.py
```
Runs analysis on built-in sample data.
- If `GOOGLE_API_KEY` is set → calls Gemini and returns full AI analysis
- If not set → returns heuristic analysis

---

### `routes/analyze_route.py` — Standalone API server (port 5001)
```bash
python routes/analyze_route.py
```
Starts a micro-server. Test it with curl:
```bash
curl -X POST http://localhost:5001/analyze \
     -F "files[]=@your_document.docx" | python -m json.tool
```

---

### `routes/document360_route.py` — Standalone D360 server (port 5002)
```bash
python routes/document360_route.py
```
Starts a micro-server for Document360 import testing.

---

### `run.py` — Full application (port 5000)
```bash
python run.py
```
Starts the complete web application.

---

## How to Use the Website

### Tab 1 — Analyse

1. **Drag and drop** your files onto the upload zone, or click **Browse Files**
2. You can select:
   - Single `.docx` or `.pdf` file
   - Multiple `.docx` and/or `.pdf` files at once
   - A `.zip` archive containing `.docx` and/or `.pdf` files
3. Your selected files appear in the **file queue** below the drop zone
4. Remove individual files with the **✕** button, or click **Clear all**
5. Click **Analyse Documents** to process

**Results shown for each document:**
- 8 key metrics (pages, words, paragraphs, headings, tables, images, list items, avg words/para)
- Migration score ring (0–100) with colour coding (green ≥75, amber ≥50, red <50)
- Status badges for readability, clarity, structural quality, migration readiness
- Migration effort bar (Low / Medium / High)
- Executive summary paragraph
- Three separate cards: Strengths, Issues, Recommendations
- Full document structure tree (heading hierarchy)

When multiple documents are analysed, use the **document tabs** to switch between results.

---

### Tab 2 — HTML Preview

- Select which document to preview from the dropdown
- See the rendered HTML conversion of your document
- Use **Copy HTML** to copy to clipboard
- Use **Download HTML** to save a complete standalone HTML file
- Any conversion warnings (e.g. unsupported formatting) appear below the preview

---

### Tab 3 — Document360

1. Analyse a document in the **Analyse** tab first
2. Enter your **API Token** from Document360
3. Enter your **Project Version ID** from Document360
4. Enter an **Article Title** (pre-filled with the filename)
5. If multiple documents were analysed, select which one to import
6. Click **Import to Document360** — the article is created as a draft

---

## API Reference

### `POST /analyze`

Analyse one or more documents.

**Request:** `multipart/form-data`

| Field | Type | Required | Description |
|---|---|---|---|
| `files[]` | file(s) | Yes | One or more `.docx`, `.pdf`, or `.zip` files |

**Response:**
```json
{
  "results": [
    {
      "filename": "report.docx",
      "file_type": "docx",
      "metrics": {
        "estimated_pages": 5,
        "word_count": 1240,
        "paragraph_count": 42,
        "heading_count": 8,
        "table_count": 2,
        "image_count": 3,
        "list_items": 15,
        "avg_words_per_paragraph": 29.5,
        "unique_heading_levels": [1, 2, 3]
      },
      "structure": {
        "headings": [
          { "level": 1, "text": "Introduction" },
          { "level": 2, "text": "Background" }
        ]
      },
      "ai_analysis": {
        "readability_level": "Medium",
        "readability_score": 7,
        "content_clarity": "High",
        "structural_quality": "Well-organized",
        "migration_readiness": "Ready",
        "migration_score": 82,
        "complexity_analysis": "...",
        "strengths": ["...", "...", "..."],
        "issues": ["...", "...", "..."],
        "recommendations": ["...", "...", "...", "..."],
        "estimated_migration_effort": "Low (< 1 hour)",
        "document360_compatibility": "High",
        "summary": "..."
      },
      "html_content": "<h1>...</h1><p>...</p>...",
      "conversion_messages": []
    }
  ],
  "errors": []
}
```

---

### `POST /document360/import`

Import a converted HTML document into Document360.

**Request:** `application/json`

```json
{
  "api_token":          "your-document360-api-token",
  "project_version_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "title":              "My Article Title",
  "html_content":       "<h1>Title</h1><p>Body content</p>"
}
```

**Response (success):**
```json
{
  "success": true,
  "response": { ... }
}
```

**Response (error):**
```json
{
  "error": "Document360 API error (HTTP 401)",
  "detail": "..."
}
```

---

## Output Format

The JSON report structure for each document:

```
{
  filename              → original file name
  file_type             → "docx" or "pdf"
  metrics → {
    estimated_pages           → approximate page count
    word_count                → total words
    paragraph_count           → non-heading paragraphs
    heading_count             → total headings found
    table_count               → tables (docx only)
    image_count               → embedded images
    list_items                → list paragraphs (docx only)
    avg_words_per_paragraph   → average paragraph length
    unique_heading_levels     → e.g. [1, 2, 3]
  }
  structure → {
    headings → [ { level, text } ... ]  (up to 50)
  }
  ai_analysis → {
    readability_level         → Easy / Medium / Complex
    readability_score         → 1–10
    content_clarity           → High / Medium / Low
    structural_quality        → Well-organized / Moderate / Fragmented
    migration_readiness       → Ready / Needs Minor Fixes / Needs Major Restructuring
    migration_score           → 0–100
    complexity_analysis       → 2–3 sentence analysis
    strengths                 → list of 3 strengths
    issues                    → list of 3 issues
    recommendations           → list of 4 recommendations
    estimated_migration_effort→ Low / Medium / High
    document360_compatibility → High / Medium / Low
    summary                   → executive summary paragraph
  }
  html_content          → converted HTML string
  conversion_messages   → list of mammoth warnings (docx only)
}
```

---

## Document360 Setup

To import documents into Document360 you need two credentials:

### Get your API Token
1. Log into your Document360 workspace at `app.document360.io`
2. Go to **Settings → API Tokens**
3. Click **Add API Token**
4. Give it a name (e.g. "DocMigrate") and enable **Article Write** permission
5. Copy the generated token

### Get your Project Version ID
1. Go to **Settings → Project Versions**
2. Find your target project version
3. Copy the UUID (format: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`)

### Import
Paste both values into the **Document360 tab** in the UI and click **Import to Document360**.
The article will be created as a **draft** — review it in Document360 before publishing.

---

## Google Gemini AI Setup

### Get a free API key
1. Go to **Google AI Studio**: https://aistudio.google.com/app/apikey
2. Click **Create API Key**
3. Copy the key (starts with `AIza...`)

### Set the key
```bash
export GOOGLE_API_KEY=AIzaSy...your-key-here
```

### Free tier limits
- The `gemini-1.5-flash` model used by default has a generous free tier
- Typical document analysis uses ~1,000–3,000 tokens per document
- See current limits at: https://ai.google.dev/pricing

### Without a key
The tool runs in **heuristic mode** — documents are scored using structural metrics:
- Content volume (word count)
- Heading structure (count and hierarchy)
- Paragraph balance (average length)
- Heading-to-paragraph ratio
- Base parseable bonus

Heuristic scores are reliable for basic migration triage but lack AI-driven insight into
content quality, terminology consistency, or topic coherence.

---

## Troubleshooting

### Server won't start
```
ModuleNotFoundError: No module named 'flask'
```
→ Run `pip install flask` and retry.

---

### File upload fails with 413 error
The file is too large. Default limit is 200 MB.
Increase it in `config.py`:
```python
MAX_UPLOAD_BYTES = 500 * 1024 * 1024  # 500 MB
```

---

### ZIP extraction produces no results
Check that your ZIP contains files with `.docx` or `.pdf` extensions.
Files in subdirectories inside the ZIP are also supported.
Hidden files (starting with `.` or `__`) are skipped automatically.

---

### AI analysis returns heuristic results even with a key set
Check that the key is set in the same terminal session:
```bash
echo $GOOGLE_API_KEY    # macOS/Linux
echo %GOOGLE_API_KEY%   # Windows CMD
```
If empty, re-export the key and restart the server.

---

### DOCX conversion warnings
Warnings like `"Unsupported element: w:sdt"` are from Mammoth's HTML converter.
They are cosmetic — the HTML is still usable. Complex formatting (text boxes, SmartArt,
custom styles) may be simplified during conversion.

---

### Port 5000 already in use
Change the port in `config.py`:
```python
PORT = 5001
```
Then visit `http://localhost:5001`.

---

### "No module named google.genai"
```bash
pip install google-genai
```
Make sure you install `google-genai` (new package), not `google-generativeai` (deprecated).

---

## Bug Fixes & Changelog

### v3.0 (current)
- **New:** Multiple file upload with file queue and remove buttons
- **New:** ZIP archive support — extract and process all docs inside
- **New:** Google Gemini AI replaces Anthropic API
- **New:** Professional light theme (Inter font, white/blue colour system)
- **New:** Per-document tabs for multi-file results
- **New:** Document selector in Preview and Document360 tabs
- **New:** Combined JSON download for all documents
- **Fix:** Score capped at misleading 100 — replaced with 5-factor weighted formula
- **Fix:** "Close" button floating over cards — z-index and autocomplete isolation
- **Fix:** Strengths + Issues cramped in one card — now three separate equal cards
- **Fix:** Raw API error message shown to user — suppressed in heuristic mode
- **Fix:** No heuristic indicator — amber warning banner added

### v2.0
- Modular Python structure (parsers, analyzer, routes)
- Heuristic fallback scoring
- Three separate Strengths / Issues / Recommendations cards

### v1.0
- Initial single-file Flask application
- Basic DOCX and PDF parsing
- Anthropic Claude AI analysis

---

## Dependencies

```
flask>=2.0
python-docx>=0.8.11
PyMuPDF>=1.21.0
mammoth>=1.5.0
requests>=2.28.0
google-genai>=0.5.0
Werkzeug>=2.0
```

Install all at once:
```bash
pip install flask python-docx PyMuPDF mammoth requests google-genai
```

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│  SETUP                                                      │
│  pip install flask python-docx PyMuPDF mammoth requests     │
│  pip install google-genai                                   │
│  export GOOGLE_API_KEY=AIza...                              │
│                                                             │
│  RUN                                                        │
│  python config.py          ← verify environment            │
│  python run.py             ← start server                  │
│  open http://localhost:5000                                 │
│                                                             │
│  TEST INDIVIDUAL FILES                                      │
│  python config.py                    ← env check           │
│  python parsers/docx_parser.py       ← parse test          │
│  python parsers/pdf_parser.py        ← parse test          │
│  python analyzer/ai_analyzer.py      ← AI test             │
│  python routes/analyze_route.py      ← API on :5001        │
│  python routes/document360_route.py  ← D360 on :5002       │
└─────────────────────────────────────────────────────────────┘
```
