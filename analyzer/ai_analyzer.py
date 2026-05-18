"""
analyzer/ai_analyzer.py — Migration readiness analysis via Google Gemini
Run standalone:
    python analyzer/ai_analyzer.py
"""

import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


# ── Prompt ────────────────────────────────────────────────────────────────────
_PROMPT = """You are a senior migration specialist evaluating a document for migration \
to Document360 (a professional knowledge base platform).

Document : {filename}
File type: {doc_type}
Metrics:
  Pages              : {pages}
  Words              : {words}
  Paragraphs         : {paragraphs}
  Headings           : {headings}
  Tables             : {tables}
  Images             : {images}
  Avg words/paragraph: {avg_words}

Top headings: {top_headings}

Content sample:
\"\"\"
{snippet}
\"\"\"

Analyse this document's migration readiness for Document360.
Return ONLY valid JSON — no markdown, no code fences, no extra text:
{{
  "readability_level":          "Easy|Medium|Complex",
  "readability_score":          <integer 1-10>,
  "content_clarity":            "High|Medium|Low",
  "structural_quality":         "Well-organized|Moderate|Fragmented",
  "migration_readiness":        "Ready|Needs Minor Fixes|Needs Major Restructuring",
  "migration_score":            <integer 0-100>,
  "complexity_analysis":        "<2-3 sentence analysis>",
  "strengths":                  ["<s1>","<s2>","<s3>"],
  "issues":                     ["<i1>","<i2>","<i3>"],
  "recommendations":            ["<r1>","<r2>","<r3>","<r4>"],
  "estimated_migration_effort": "Low (< 1 hour)|Medium (1-4 hours)|High (4+ hours)",
  "document360_compatibility":  "High|Medium|Low",
  "summary":                    "<one paragraph executive summary>"
}}"""


# ── Heuristic fallback ────────────────────────────────────────────────────────
def _heuristic(metrics: dict, reason: str) -> dict:
    wc  = metrics["word_count"]
    hc  = metrics["heading_count"]
    pc  = metrics["paragraph_count"]
    avg = metrics["avg_words_per_paragraph"]

    vol   = min(20, int(wc / 100))
    head  = 0 if hc == 0 else (min(20, hc * 2) if hc <= 15 else max(8, 20 - int((hc - 15) * 0.5)))
    para  = 20 if 30 <= avg <= 80 else (12 if (15 <= avg < 30 or 80 < avg <= 150) else 5)
    ratio = hc / pc if pc > 0 else 0
    rat   = 20 if 0.05 <= ratio <= 0.30 else (8 if ratio < 0.05 else 12)
    score = 20 + vol + head + para + rat

    if score >= 75:   readiness, clarity, structure = "Ready", "High", "Well-organized"
    elif score >= 50: readiness, clarity, structure = "Needs Minor Fixes", "Medium", "Moderate"
    else:             readiness, clarity, structure = "Needs Major Restructuring", "Low", "Fragmented"

    rl = "Complex" if avg > 120 else ("Easy" if avg < 25 else "Medium")

    return {
        "readability_level":          rl,
        "readability_score":          min(10, max(1, score // 10)),
        "content_clarity":            clarity,
        "structural_quality":         structure,
        "migration_readiness":        readiness,
        "migration_score":            score,
        "complexity_analysis":        (
            f"Document has {wc:,} words across {pc} paragraphs with {hc} headings "
            f"(avg {avg} words/para). Heuristic mode: {reason}"
        ),
        "strengths": [
            f"Contains {wc:,} words of parseable content",
            f"{hc} heading(s) provide navigational structure" if hc > 0 else "Document text extracted successfully",
            f"Avg {avg} words/para is well-balanced" if 20 <= avg <= 100 else "Document is machine-readable",
        ],
        "issues": [
            "GOOGLE_API_KEY not configured — using structural estimate only",
            "Manual content review recommended before migrating",
            "Set GOOGLE_API_KEY in .env file for full AI analysis",
        ],
        "recommendations": [
            "Add your Google API key to the .env file for Gemini AI analysis.",
            "Review heading hierarchy to ensure logical H1 › H2 › H3 nesting.",
            "Break up paragraphs over 100 words for better readability." if avg > 100 else "Paragraph lengths look reasonable for Document360.",
            "Add more section headings to improve navigation." if hc < 3 else "Verify all heading styles are consistent.",
        ],
        "estimated_migration_effort": (
            "Low (< 1 hour)"     if score >= 75 else
            "Medium (1-4 hours)" if score >= 50 else
            "High (4+ hours)"
        ),
        "document360_compatibility": (
            "High"   if score >= 75 else
            "Medium" if score >= 50 else
            "Low"
        ),
        "summary": (
            f"Heuristic analysis only (GOOGLE_API_KEY not set). "
            f"Document has {wc:,} words across {pc} paragraphs with {hc} headings. "
            f"Estimated migration score: {score}/100 — {readiness}. "
            f"Add GOOGLE_API_KEY to .env file for a full Gemini AI report."
        ),
    }


# ── Main analysis function ────────────────────────────────────────────────────
def ai_analyze(parsed_data: dict, filename: str) -> dict:
    """
    Analyse document using Google Gemini AI (google-genai v2.x SDK).
    Falls back to heuristic scoring if API key is missing or call fails.
    """
    metrics  = parsed_data["metrics"]
    headings = parsed_data["structure"]["headings"]

    if not config.GOOGLE_API_KEY:
        return _heuristic(metrics, "GOOGLE_API_KEY not set")

    prompt = _PROMPT.format(
        filename     = filename,
        doc_type     = parsed_data["type"].upper(),
        pages        = metrics["estimated_pages"],
        words        = metrics["word_count"],
        paragraphs   = metrics["paragraph_count"],
        headings     = metrics["heading_count"],
        tables       = metrics.get("table_count", "N/A"),
        images       = metrics["image_count"],
        avg_words    = metrics["avg_words_per_paragraph"],
        top_headings = json.dumps([h["text"] for h in headings[:10]]),
        snippet      = parsed_data["full_text"][:3000],
    )

    try:
        from google import genai

        # ── google-genai v2.x API ─────────────────────────────────────────────
        client   = genai.Client(api_key=config.GOOGLE_API_KEY)
        response = client.models.generate_content(
            model    = config.GEMINI_MODEL,   # "gemini-2.0-flash"
            contents = prompt,
        )
        raw = response.text.strip()

        # Strip any accidental markdown fences
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$",           "", raw)

        result = json.loads(raw)
        return result

    except json.JSONDecodeError as jde:
        # Gemini returned text but not valid JSON — use heuristic
        return _heuristic(metrics, f"Gemini returned non-JSON response: {str(jde)[:80]}")

    except Exception as exc:
        err_msg = str(exc)
        # Provide a clear message for common errors
        if "API_KEY_INVALID" in err_msg or "invalid" in err_msg.lower():
            reason = "Invalid API key — check your GOOGLE_API_KEY in .env"
        elif "quota" in err_msg.lower():
            reason = "API quota exceeded — try again later or upgrade plan"
        elif "404" in err_msg or "not found" in err_msg.lower():
            reason = f"Model '{config.GEMINI_MODEL}' not found — check model name in config.py"
        elif "403" in err_msg or "permission" in err_msg.lower():
            reason = "API key does not have permission — check key scopes in Google AI Studio"
        else:
            reason = err_msg[:120]
        return _heuristic(metrics, reason)


# ── CLI self-test ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    sample = {
        "type": "docx",
        "metrics": {
            "estimated_pages": 4, "word_count": 820, "paragraph_count": 22,
            "heading_count": 7, "table_count": 2, "image_count": 1,
            "list_items": 10, "avg_words_per_paragraph": 37.3,
            "unique_heading_levels": [1, 2],
        },
        "structure": {"headings": [
            {"level": 1, "text": "Introduction"}, {"level": 2, "text": "Background"},
            {"level": 2, "text": "Scope"},        {"level": 1, "text": "Methodology"},
            {"level": 2, "text": "Tools"},        {"level": 1, "text": "Results"},
            {"level": 2, "text": "Conclusion"},
        ]},
        "full_text": (
            "This report describes our methodology and findings. "
            "The introduction provides context and scope. "
            "Background covers relevant prior work. "
            "Methodology details the tools and process used. "
            "Results present key findings with supporting data."
        ),
    }

    has_key = bool(config.GOOGLE_API_KEY)
    print(f"Testing AI analyzer — {'Gemini AI mode' if has_key else 'Heuristic mode (no API key)'}...\n")
    result = ai_analyze(sample, "sample_report.docx")
    print(json.dumps(result, indent=2))
