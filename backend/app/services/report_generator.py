from app.services.docx_report_generator import generate_docx_report
from app.services.html_report_generator import generate_html_report
from app.services.markdown_report_generator import generate_markdown_report


class ReportGenerator:
    def generate(self, scan: dict, report_format: str = "markdown") -> tuple[bytes | str, str, str]:
        markdown = generate_markdown_report(scan)
        normalized = report_format.lower()
        if normalized == "html":
            return generate_html_report(markdown), "text/html; charset=utf-8", "devpilot-scan-report.html"
        if normalized == "docx":
            return (
                generate_docx_report(markdown),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "devpilot-scan-report.docx",
            )
        return markdown, "text/markdown; charset=utf-8", "devpilot-scan-report.md"

    def as_payload(self, scan: dict) -> dict:
        markdown = generate_markdown_report(scan)
        return {
            "markdown": markdown,
            "html": generate_html_report(markdown),
        }
