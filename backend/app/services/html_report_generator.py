import html
import re


def generate_html_report(markdown: str) -> str:
    body = []
    in_code = False
    in_ul = False
    in_table = False
    table_lines: list[str] = []

    def close_ul() -> None:
        nonlocal in_ul
        if in_ul:
            body.append("</ul>")
            in_ul = False

    def close_table() -> None:
        nonlocal in_table, table_lines
        if in_table:
            body.append(_render_table(table_lines))
            table_lines = []
            in_table = False

    for raw in markdown.splitlines():
        line = raw.rstrip()
        if line.startswith("```"):
            close_ul()
            close_table()
            body.append("</code></pre>" if in_code else "<pre><code>")
            in_code = not in_code
            continue
        if in_code:
            body.append(html.escape(line) + "\n")
            continue
        if line.startswith("|"):
            close_ul()
            in_table = True
            table_lines.append(line)
            continue
        close_table()
        if line.startswith("# "):
            close_ul()
            body.append(f"<h1>{_inline(line[2:])}</h1>")
        elif line.startswith("## "):
            close_ul()
            body.append(f"<section class=\"report-section\"><h2>{_inline(line[3:])}</h2>")
        elif line.startswith("- "):
            if not in_ul:
                body.append("<ul>")
                in_ul = True
            body.append(f"<li>{_inline(line[2:])}</li>")
        elif not line:
            close_ul()
            body.append("")
        else:
            close_ul()
            body.append(f"<p>{_inline(line)}</p>")
    close_ul()
    close_table()
    return "<article class=\"report-document\">" + "\n".join(body) + "</section></article>"


def _render_table(lines: list[str]) -> str:
    rows = []
    for index, line in enumerate(lines):
        if index == 1 and set(line.replace("|", "").strip()) <= {"-", " ", ":"}:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        tag = "th" if index == 0 else "td"
        rows.append("<tr>" + "".join(f"<{tag}>{_inline(cell)}</{tag}>" for cell in cells) + "</tr>")
    return "<table>" + "".join(rows) + "</table>"


def _inline(value: str) -> str:
    escaped = html.escape(value)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped.replace("&lt;br&gt;", "<br>")
