from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

from app.services.docx_report_generator import generate_docx_report
from app.services.document_report_generator import generate_agent_markdown
from app.services.html_report_generator import generate_html_report

REPORT_STORE: dict[str, dict[str, str]] = {}


@dataclass
class AgentRawResult:
    module_name: str
    summary: dict[str, Any]
    details: dict[str, Any]
    risks: list[Any] = field(default_factory=list)
    recommendations: list[Any] = field(default_factory=list)
    generated_code: list[Any] | None = None


@dataclass
class AgentDocumentReport:
    title: str
    executive_summary: str
    sections: list[dict[str, Any]]
    tables: list[dict[str, Any]]
    risks: list[Any]
    recommendations: list[Any]
    conclusion: str
    download_links: dict[str, str]


def format_agent_response(module_name: str, raw: dict[str, Any], debug: bool = False) -> dict[str, Any]:
    markdown = generate_agent_markdown(module_name, raw)
    html = generate_html_report(markdown)
    report_id = str(uuid.uuid4())
    REPORT_STORE[report_id] = {"markdown": markdown, "html": html}
    response: dict[str, Any] = {
        "format": "document",
        "contentType": "markdown",
        "content": markdown,
        "html": html,
        "downloadLinks": {
            "markdown": f"/api/reports/{report_id}?format=markdown",
            "html": f"/api/reports/{report_id}?format=html",
            "docx": f"/api/reports/{report_id}?format=docx",
        },
    }
    if debug:
        response["raw"] = raw
    return response


def get_formatted_report(report_id: str, report_format: str) -> tuple[bytes | str, str, str]:
    if report_id not in REPORT_STORE:
        raise KeyError(report_id)
    markdown = REPORT_STORE[report_id]["markdown"]
    normalized = report_format.lower()
    if normalized == "html":
        return REPORT_STORE[report_id]["html"], "text/html; charset=utf-8", "devpilot-agent-report.html"
    if normalized == "docx":
        return (
            generate_docx_report(markdown),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "devpilot-agent-report.docx",
        )
    return markdown, "text/markdown; charset=utf-8", "devpilot-agent-report.md"
