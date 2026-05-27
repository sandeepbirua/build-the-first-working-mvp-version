from __future__ import annotations

import re

DESTRUCTIVE = re.compile(r"\b(insert|update|delete|drop|alter|truncate|create|merge|grant|revoke)\b", re.I)


def classify_sql(sql: str) -> dict:
    stripped = sql.strip()
    is_select = bool(re.match(r"^(with\b.*?select|select)\b", stripped, flags=re.I | re.S))
    destructive = bool(DESTRUCTIVE.search(stripped))
    return {
        "is_select": is_select,
        "is_destructive": destructive,
        "requires_approval": True,
        "risk": "high" if destructive else "medium" if not is_select else "low",
    }


def generate_select(question: str, schema: dict) -> str:
    tables = schema.get("tables") or []
    table = tables[0]["name"] if tables else "your_table"
    lowered = question.lower()
    if "count" in lowered or "how many" in lowered:
        return f"SELECT COUNT(*) AS total_count\nFROM {table};"
    if "latest" in lowered or "recent" in lowered:
        date_col = _find_column(tables, ("created", "date", "updated")) or "created_at"
        return f"SELECT *\nFROM {table}\nORDER BY {date_col} DESC\nLIMIT 50;"
    return f"SELECT *\nFROM {table}\nLIMIT 100;"


def explain_sql(sql: str) -> list[str]:
    lowered = sql.lower()
    notes = []
    if " join " in lowered:
        notes.append("The query joins multiple datasets; verify join keys are indexed and cardinality is expected.")
    if " where " in lowered:
        notes.append("The WHERE clause filters rows before projection; check that filter columns have useful indexes.")
    if " group by " in lowered:
        notes.append("Aggregation is present; validate grouping columns match the business grain.")
    if not notes:
        notes.append("This query reads data and returns the selected columns from the target table or expression.")
    return notes


def optimize_sql(sql: str) -> list[str]:
    lowered = sql.lower()
    suggestions = []
    if "select *" in lowered:
        suggestions.append("Replace SELECT * with explicit columns to reduce network and memory usage.")
    if " where " in lowered and " index" not in lowered:
        suggestions.append("Consider indexes on columns used in WHERE, JOIN, and ORDER BY clauses.")
    if " like '%" in lowered:
        suggestions.append("Leading wildcard LIKE filters usually prevent index seeks; consider full-text search.")
    if not suggestions:
        suggestions.append("No obvious anti-pattern found. Review execution plan for scans, spills, and missing indexes.")
    return suggestions


def _find_column(tables: list[dict], names: tuple[str, ...]) -> str:
    for table in tables:
        for column in table.get("columns", []):
            if any(name in column.get("name", "").lower() for name in names):
                return column["name"]
    return ""
