"""
routes/document360_route.py — /document360/import endpoint
Run standalone:
    python routes/document360_route.py
"""

import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Blueprint, request, jsonify
import requests as req
import config

d360_bp = Blueprint("document360", __name__)


@d360_bp.route("/document360/import", methods=["POST"])
def document360_import():
    data = request.get_json(force=True, silent=True) or {}

    api_token          = data.get("api_token", "").strip()
    project_version_id = data.get("project_version_id", "").strip()
    html_content       = data.get("html_content", "").strip()
    title              = data.get("title", "Imported Document").strip()

    missing = [f for f, v in [
        ("api_token", api_token),
        ("project_version_id", project_version_id),
        ("html_content", html_content),
    ] if not v]
    if missing:
        return jsonify({"error": f"Missing: {', '.join(missing)}"}), 400

    try:
        resp = req.post(
            config.D360_API_URL,
            headers={"api_token": api_token, "Content-Type": "application/json"},
            json={"title": title, "html_content": html_content,
                  "project_version_id": project_version_id,
                  "is_shared_article": False, "status": 0},
            timeout=20,
        )
        resp.raise_for_status()
        return jsonify({"success": True, "response": resp.json()})
    except req.exceptions.HTTPError as e:
        try:   detail = e.response.json()
        except: detail = e.response.text
        return jsonify({"error": f"Document360 API error (HTTP {e.response.status_code})", "detail": detail}), 400
    except req.exceptions.Timeout:
        return jsonify({"error": "Document360 API timed out"}), 504
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    from flask import Flask
    config.ensure_dirs()
    app = Flask(__name__)
    app.register_blueprint(d360_bp)
    print("document360_route.py — standalone server on port 5002")
    app.run(host="127.0.0.1", port=5002, debug=True)
