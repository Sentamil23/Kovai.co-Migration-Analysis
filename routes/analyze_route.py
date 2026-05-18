"""
routes/analyze_route.py — /analyze endpoint (multi-file + zip support)
Run standalone:
    python routes/analyze_route.py
"""

import sys, os, zipfile, tempfile, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

import config
from parsers.docx_parser  import parse_docx
from parsers.pdf_parser   import parse_pdf
from analyzer.ai_analyzer import ai_analyze

analyze_bp = Blueprint("analyze", __name__)


def _process_one(filepath: str, filename: str) -> dict:
    """Parse + analyse a single .docx or .pdf file. Returns result dict."""
    ext    = filename.rsplit(".", 1)[1].lower()
    parsed = parse_docx(filepath) if ext == "docx" else parse_pdf(filepath)
    ai     = ai_analyze(parsed, filename)
    return {
        "filename":            filename,
        "file_type":           ext,
        "metrics":             parsed["metrics"],
        "structure":           parsed["structure"],
        "ai_analysis":         ai,
        "html_content":        parsed["html_content"],
        "conversion_messages": parsed.get("conversion_messages", []),
    }


@analyze_bp.route("/analyze", methods=["POST"])
def analyze():
    """
    POST /analyze
    Accepts one or more files via multipart form field 'files[]'.
    Supports .docx, .pdf, and .zip (containing .docx/.pdf files).
    Returns: { results: [...], errors: [...] }
    """
    uploaded = request.files.getlist("files[]")
    if not uploaded:
        # Fallback: single file field named 'file'
        single = request.files.get("file")
        if single:
            uploaded = [single]

    if not uploaded or all(f.filename == "" for f in uploaded):
        return jsonify({"error": "No files provided"}), 400

    results = []
    errors  = []
    tmp_dir = tempfile.mkdtemp(dir=config.UPLOAD_DIR)

    try:
        for upload in uploaded:
            if not upload.filename:
                continue

            orig_name = secure_filename(upload.filename)
            save_path = os.path.join(tmp_dir, orig_name)
            upload.save(save_path)

            ext = orig_name.rsplit(".", 1)[-1].lower() if "." in orig_name else ""

            if ext == "zip":
                # Extract zip and process each supported file inside
                try:
                    with zipfile.ZipFile(save_path, "r") as zf:
                        for zip_entry in zf.namelist():
                            # Skip hidden/system files
                            if zip_entry.startswith("__") or os.path.basename(zip_entry).startswith("."):
                                continue
                            entry_ext = zip_entry.rsplit(".", 1)[-1].lower() if "." in zip_entry else ""
                            if entry_ext not in ("docx", "pdf"):
                                continue
                            entry_name = os.path.basename(zip_entry)
                            if not entry_name:
                                continue
                            entry_path = os.path.join(tmp_dir, secure_filename(entry_name))
                            with zf.open(zip_entry) as src, open(entry_path, "wb") as dst:
                                dst.write(src.read())
                            try:
                                results.append(_process_one(entry_path, entry_name))
                            except Exception as e:
                                errors.append({"filename": entry_name, "error": str(e)})
                            finally:
                                try: os.remove(entry_path)
                                except: pass
                except zipfile.BadZipFile:
                    errors.append({"filename": orig_name, "error": "Invalid or corrupted ZIP file"})

            elif ext in ("docx", "pdf"):
                try:
                    results.append(_process_one(save_path, orig_name))
                except Exception as e:
                    errors.append({"filename": orig_name, "error": str(e)})
            else:
                errors.append({"filename": orig_name, "error": f"Unsupported file type: .{ext}"})

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    if not results and errors:
        return jsonify({"error": errors[0]["error"], "all_errors": errors}), 400

    return jsonify({"results": results, "errors": errors})


if __name__ == "__main__":
    from flask import Flask
    config.ensure_dirs()
    app = Flask(__name__)
    app.register_blueprint(analyze_bp)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES
    print("analyze_route.py — standalone server on port 5001")
    print("POST http://localhost:5001/analyze  (field: 'files[]')")
    app.run(host="127.0.0.1", port=5001, debug=True)
