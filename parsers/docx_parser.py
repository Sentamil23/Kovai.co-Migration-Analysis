"""
parsers/docx_parser.py — Microsoft Word (.docx) parser
Run standalone:
    python parsers/docx_parser.py [path/to/file.docx]
"""

import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def parse_docx(filepath: str) -> dict:
    import docx, mammoth

    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    doc             = docx.Document(filepath)
    headings        = []
    paragraphs_text = []
    all_text_parts  = []
    list_items      = 0

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        all_text_parts.append(text)
        style_name = para.style.name if para.style else ""
        if "Heading" in style_name:
            digits = "".join(filter(str.isdigit, style_name))
            level  = int(digits) if digits else 1
            headings.append({"level": level, "text": text})
        elif "List" in style_name:
            list_items += 1
            paragraphs_text.append(text)
        else:
            paragraphs_text.append(text)

    table_count = len(doc.tables)
    image_count = sum(1 for rel in doc.part.rels.values() if "image" in rel.reltype)

    full_text  = "\n".join(all_text_parts)
    words      = full_text.split()
    word_count = len(words)
    para_count = len(paragraphs_text)
    avg_words  = round(word_count / para_count, 1) if para_count > 0 else 0
    est_pages  = max(1, round(word_count / 250))

    with open(filepath, "rb") as fh:
        result              = mammoth.convert_to_html(fh)
        html_content        = result.value
        conversion_messages = [m.message for m in result.messages]

    return {
        "type": "docx",
        "metrics": {
            "estimated_pages":         est_pages,
            "word_count":              word_count,
            "paragraph_count":         para_count,
            "heading_count":           len(headings),
            "table_count":             table_count,
            "image_count":             image_count,
            "list_items":              list_items,
            "avg_words_per_paragraph": avg_words,
            "unique_heading_levels":   sorted({h["level"] for h in headings}),
        },
        "structure":           {"headings": headings[:50]},
        "full_text":           full_text[:8000],
        "html_content":        html_content,
        "conversion_messages": conversion_messages,
    }


if __name__ == "__main__":
    import docx as _docx, tempfile

    if len(sys.argv) < 2:
        print("No file given — running built-in smoke test...\n")
        tmp = tempfile.NamedTemporaryFile(suffix=".docx", delete=False); tmp.close()
        d = _docx.Document()
        d.add_heading("Sample Title", level=1)
        d.add_heading("Section A",    level=2)
        d.add_paragraph("First paragraph with some content for testing.")
        d.add_paragraph("Second paragraph for metrics verification.")
        t = d.add_table(rows=2, cols=3)
        for i, cell in enumerate(t.rows[0].cells): cell.text = f"Header {i+1}"
        d.save(tmp.name)
        result = parse_docx(tmp.name)
        os.unlink(tmp.name)
    else:
        result = parse_docx(sys.argv[1])

    print(json.dumps({k: v for k, v in result.items() if k != "html_content"}, indent=2))
    print(f"\nHTML length: {len(result['html_content'])} chars")
