"""
parsers/pdf_parser.py — PDF parser using PyMuPDF
Run standalone:
    python parsers/pdf_parser.py [path/to/file.pdf]
"""

import sys, os, json, html as html_module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def parse_pdf(filepath: str) -> dict:
    import fitz

    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    doc             = fitz.open(filepath)
    all_page_texts  = []
    headings        = []
    paragraphs_text = []
    images_count    = 0

    for page_num, page in enumerate(doc):
        for block in page.get_text("dict")["blocks"]:
            if block["type"] == 0:
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = span["text"].strip()
                        if not text:
                            continue
                        fs   = span.get("size", 12)
                        bold = bool(span.get("flags", 0) & (2 ** 4))
                        if fs >= 18:
                            headings.append({"level": 1, "text": text, "page": page_num + 1})
                        elif fs >= 14 or (bold and fs >= 12):
                            headings.append({"level": 2, "text": text, "page": page_num + 1})
                        else:
                            paragraphs_text.append(text)
            elif block["type"] == 1:
                images_count += 1
        all_page_texts.append(page.get_text())

    full_text  = "\n".join(all_page_texts)
    words      = full_text.split()
    word_count = len(words)
    para_count = len(paragraphs_text)
    avg_words  = round(word_count / para_count, 1) if para_count > 0 else 0

    html_parts = ["<div class='pdf-content'>"]
    for page_num, page in enumerate(doc):
        html_parts.append(f"<div class='pdf-page'><div class='page-label'>— Page {page_num+1} —</div>")
        for para in page.get_text().split("\n\n"):
            para = para.strip()
            if para:
                html_parts.append(f"<p>{html_module.escape(para).replace(chr(10),'<br>')}</p>")
        html_parts.append("</div>")
    html_parts.append("</div>")
    doc.close()

    return {
        "type": "pdf",
        "metrics": {
            "estimated_pages":         len(all_page_texts),
            "word_count":              word_count,
            "paragraph_count":         para_count,
            "heading_count":           len(headings),
            "table_count":             0,
            "image_count":             images_count,
            "list_items":              0,
            "avg_words_per_paragraph": avg_words,
            "unique_heading_levels":   sorted({h["level"] for h in headings}),
        },
        "structure":           {"headings": headings[:50]},
        "full_text":           full_text[:8000],
        "html_content":        "\n".join(html_parts),
        "conversion_messages": [],
    }


if __name__ == "__main__":
    import fitz as _fitz, tempfile

    if len(sys.argv) < 2:
        print("No file given — running built-in smoke test...\n")
        tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False); tmp.close()
        pdf  = _fitz.open()
        page = pdf.new_page()
        page.insert_text((72,  72), "Main Title",  fontsize=22)
        page.insert_text((72, 110), "Subtitle",    fontsize=16)
        page.insert_text((72, 150), "Body paragraph with normal content.", fontsize=12)
        page.insert_text((72, 175), "Second paragraph with more detail.", fontsize=12)
        pdf.save(tmp.name); pdf.close()
        result = parse_pdf(tmp.name)
        os.unlink(tmp.name)
    else:
        result = parse_pdf(sys.argv[1])

    print(json.dumps({k: v for k, v in result.items() if k != "html_content"}, indent=2))
    print(f"\nHTML length: {len(result['html_content'])} chars")
