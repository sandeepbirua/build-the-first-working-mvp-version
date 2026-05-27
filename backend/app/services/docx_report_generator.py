from __future__ import annotations

import html
import re
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile


def generate_docx_report(markdown: str) -> bytes:
    document_xml = _document_xml(markdown)
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as docx:
        docx.writestr("[Content_Types].xml", CONTENT_TYPES)
        docx.writestr("_rels/.rels", RELS)
        docx.writestr("word/_rels/document.xml.rels", DOC_RELS)
        docx.writestr("word/document.xml", document_xml)
    return buffer.getvalue()


def _document_xml(markdown: str) -> str:
    paragraphs = []
    for line in markdown.splitlines():
        if not line.strip() or line.startswith("| ---") or line.startswith("```"):
            continue
        if line.startswith("# "):
            paragraphs.append(_paragraph(line[2:], "Title"))
        elif line.startswith("## "):
            paragraphs.append(_paragraph(line[3:], "Heading1"))
        elif line.startswith("- "):
            paragraphs.append(_paragraph("• " + line[2:], "Normal"))
        elif line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            paragraphs.append(_paragraph(" | ".join(cells), "Normal"))
        else:
            paragraphs.append(_paragraph(line, "Normal"))
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>{''.join(paragraphs)}<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="720" w:right="720" w:bottom="720" w:left="720"/></w:sectPr></w:body>
</w:document>"""


def _paragraph(text: str, style: str) -> str:
    clean = re.sub(r"\*\*|`", "", text)
    return f"<w:p><w:pPr><w:pStyle w:val=\"{style}\"/></w:pPr><w:r><w:t xml:space=\"preserve\">{html.escape(clean)}</w:t></w:r></w:p>"


CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>"""
