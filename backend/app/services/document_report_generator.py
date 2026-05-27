from __future__ import annotations

from datetime import datetime
from typing import Any


def generate_agent_markdown(module_name: str, raw: dict[str, Any]) -> str:
    title = _title(module_name)
    sections = _sections(module_name, raw)
    risks = raw.get("risks") or _infer_risks(module_name, raw)
    recommendations = raw.get("recommendations") or raw.get("suggestions") or _infer_recommendations(module_name, raw)
    lines = [
        f"# {title}",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  ",
        "**Format:** Professional document report  ",
        "",
        "## Executive Summary",
        "",
        _summary(module_name, raw),
        "",
    ]
    for heading, content in sections:
        lines.extend([f"## {heading}", "", content, ""])
    lines.extend(
        [
            "## Risk Areas",
            "",
            _risk_table(risks),
            "",
            "## Recommendations and Action Items",
            "",
            _bullet_list(recommendations, "No recommendations were generated."),
            "",
            "## Final Conclusion",
            "",
            _conclusion(module_name, raw),
            "",
        ]
    )
    return "\n".join(lines)


def _title(module_name: str) -> str:
    return module_name.replace("_", " ").replace("-", " ").title() + " Report"


def _summary(module_name: str, raw: dict[str, Any]) -> str:
    if module_name == "jira_story_analyzer":
        return f"The Jira story was analyzed for business requirement, acceptance criteria, impacted modules, edge cases, test cases, and developer notes. Primary requirement: **{raw.get('business_requirement', 'Not detected')}**."
    if module_name == "database_analyzer":
        return raw.get("summary", "Database metadata was analyzed for tables, views, procedures, triggers, keys, and safety considerations.")
    if module_name == "sql_assistant":
        return "The SQL assistant generated or reviewed SQL with safety classification. SQL execution remains approval-gated and destructive statements are blocked by policy."
    if module_name == "code_impact_analyzer":
        return f"Code impact analysis completed with confidence score **{raw.get('confidence', 'n/a')}** using requirement, architecture, and database signals."
    if module_name == "testing_intelligence":
        return "Testing intelligence generated practical unit, integration, API, regression, edge-case, and coverage guidance. Test files still require human approval before creation."
    if module_name == "business_capability_analyzer":
        return "Business capability analysis connected requirement context, architecture layers, and database impact into a readable business flow."
    if module_name == "patch_review":
        return "Patch review prepared a human-readable approval package with diff, risk, rollback note, and approve/reject/edit controls."
    return "The agent result has been converted from internal structured data into a readable professional report."


def _sections(module_name: str, raw: dict[str, Any]) -> list[tuple[str, str]]:
    if module_name == "jira_story_analyzer":
        return [
            ("Business Requirement", raw.get("business_requirement", "No business requirement detected.")),
            ("Acceptance Criteria", _bullet_list(raw.get("acceptance_criteria", []), "No explicit acceptance criteria found.")),
            ("Impacted Modules", _bullet_list(raw.get("impacted_modules", []), "Impacted modules require project scan context.")),
            ("Edge Cases", _bullet_list(raw.get("edge_cases", []), "No edge cases generated.")),
            ("Generated Test Cases", _bullet_list(raw.get("test_cases", []), "No test cases generated.")),
            ("Developer Notes", _bullet_list(raw.get("developer_notes", []), "No developer notes generated.")),
            ("Jira Comment Draft", "```text\n" + raw.get("jira_comment_draft", "No draft generated.") + "\n```"),
        ]
    if module_name == "database_analyzer":
        return [
            ("Schema Overview", _schema_table(raw)),
            ("Detected Project Connection Strings", _connection_table(raw.get("detected_connections", []))),
            ("Views, Procedures, and Triggers", _object_summary(raw)),
            ("Data Model Observations", "Review primary keys, foreign keys, indexes, and table naming to confirm business ownership and data lifecycle."),
            ("Safety Notes", "Metadata reading is safe. SELECT execution requires approval. INSERT/UPDATE/DELETE/DDL require explicit confirmation and remain blocked in the MVP execution path."),
        ]
    if module_name == "sql_assistant":
        return [
            ("SQL Draft or Reviewed Query", "```sql\n" + (raw.get("sql") or "No SQL generated.") + "\n```"),
            ("Safety Classification", _dict_table(raw.get("analysis", {}))),
            ("Explanation", _bullet_list(raw.get("explanation", []), "No explanation generated.")),
            ("Optimization Suggestions", _bullet_list(raw.get("suggestions", []), "No optimization suggestions generated.")),
        ]
    if module_name == "code_impact_analyzer":
        return [
            ("Impacted Files", _records_table(raw.get("impacted_files", []), ["file", "layer", "confidence", "reason"])),
            ("Impacted Database Objects", _records_table(raw.get("impacted_tables", []), ["table", "confidence", "reason"])),
            ("Reasoning", raw.get("reason", "No reasoning provided.")),
        ]
    if module_name == "testing_intelligence":
        return [
            ("Existing Test Framework", "Detected framework depends on project scan. Review test layer and package dependencies for pytest, xUnit/NUnit/Moq, JUnit, or Jest."),
            ("Test Discovery", _test_discovery(raw.get("test_discovery", {}))),
            ("Test Execution Result", _test_execution(raw.get("test_execution", {}))),
            ("Missing Test Coverage", "Prioritize services, controllers, repository methods, validation rules, and changed business workflows."),
            ("Generated Unit Test Cases", _bullet_list(raw.get("unit_tests", []), "No unit tests generated.")),
            ("Integration Test Cases", _bullet_list(raw.get("integration_tests", []), "No integration tests generated.")),
            ("API Test Cases", _bullet_list(raw.get("api_tests", []), "No API tests generated.")),
            ("Mocking Strategy", "Mock repositories, external APIs, clocks, message buses, feature flags, and loggers at system boundaries."),
            ("Edge and Negative Scenarios", _coverage_matrix(raw.get("coverage_matrix", []))),
            ("Generated Test Code Preview", "```python\n" + raw.get("sample_pytest", "") + "\n```\n\n```csharp\n" + raw.get("sample_xunit", "") + "\n```"),
            ("Approval Requirement", "Generated tests are suggestions only. Human approval is required before writing or modifying test files."),
        ]
    if module_name == "business_capability_analyzer":
        return [
            ("Plain Language Business Flow", raw.get("plain_language_flow", "Business flow not available.")),
            ("Code Impact", _dict_table(raw.get("code_impact", {}))),
            ("Database Impact", _bullet_list(raw.get("database_impact", []), "No database impact detected.")),
            ("Open Questions", _bullet_list(raw.get("questions", []), "No open questions generated.")),
        ]
    if module_name == "patch_review":
        return [
            ("Patch Metadata", _dict_table({key: raw.get(key) for key in ("id", "file_path", "risk", "status", "rollback_note")})),
            ("Diff Preview", "```diff\n" + raw.get("diff", "No diff generated.") + "\n```"),
            ("Approval Controls", "User can approve, reject, or apply edited content. Files are written only after approval."),
        ]
    if module_name == "jira_comment_generator":
        return [
            ("Generated Jira Comment", "```text\n" + raw.get("comment", "No comment generated.") + "\n```"),
            ("Posting Policy", "Posting to Jira requires explicit approval and API configuration."),
        ]
    return [("Detailed Results", _generic_content(raw))]


def _schema_table(raw: dict[str, Any]) -> str:
    tables = raw.get("tables", [])
    if not tables:
        return "No tables detected."
    rows = ["| Table | Columns | Primary Keys | Foreign Keys | Indexes |", "| --- | ---: | --- | --- | --- |"]
    for table in tables[:40]:
        rows.append(
            f"| `{table.get('name')}` | {len(table.get('columns', []))} | {', '.join(table.get('primary_keys', [])) or 'None'} | {len(table.get('foreign_keys', []))} | {', '.join(table.get('indexes', [])) or 'None detected'} |"
        )
    return "\n".join(rows)


def _object_summary(raw: dict[str, Any]) -> str:
    return "\n".join(
        [
            f"- Views: {', '.join(raw.get('views', [])) or 'None detected'}",
            f"- Stored procedures: {', '.join(raw.get('procedures', [])) or 'None detected'}",
            f"- Triggers: {', '.join(raw.get('triggers', [])) or 'None detected'}",
        ]
    )


def _connection_table(connections: list[dict]) -> str:
    if not connections:
        return "No connection strings were detected in the scanned project."
    return _records_table(connections, ["file", "dialect", "value", "sqlite_path", "usable_for_schema"])


def _test_discovery(discovery: dict[str, Any]) -> str:
    if not discovery:
        return "Test discovery has not been run yet."
    command = " ".join(discovery.get("command", [])) or "No executable test command detected."
    files = discovery.get("test_files", [])
    file_list = _bullet_list(files[:20], "No test files detected.")
    return f"**Status:** {discovery.get('reason', 'Unknown')}\n\n**Command:** `{command}`\n\n**Detected test files:**\n{file_list}"


def _test_execution(execution: dict[str, Any]) -> str:
    if not execution:
        return "Tests have not been executed. Use the approved test execution action in the UI."
    if not execution.get("executed"):
        return execution.get("output", "Test execution did not run.")
    status = "Passed" if execution.get("passed") else "Failed"
    return f"**Status:** {status}\n\n**Exit code:** {execution.get('exit_code')}\n\n```text\n{execution.get('output', '')}\n```"


def _coverage_matrix(items: list[dict]) -> str:
    return _records_table(items, ["area", "priority", "status"]) if items else "No coverage matrix generated."


def _dict_table(values: dict) -> str:
    if not values:
        return "No structured details available."
    rows = ["| Field | Value |", "| --- | --- |"]
    for key, value in values.items():
        rows.append(f"| {key} | {value} |")
    return "\n".join(rows)


def _records_table(records: list[dict], fields: list[str]) -> str:
    if not records:
        return "No records detected."
    rows = ["| " + " | ".join(field.replace("_", " ").title() for field in fields) + " |", "| " + " | ".join("---" for _ in fields) + " |"]
    for record in records[:40]:
        rows.append("| " + " | ".join(str(record.get(field, "")) for field in fields) + " |")
    return "\n".join(rows)


def _bullet_list(items: list | str, empty: str) -> str:
    if isinstance(items, str):
        return items or empty
    if not items:
        return empty
    return "\n".join(f"- {item}" for item in items)


def _generic_content(raw: dict[str, Any]) -> str:
    sections = []
    for key, value in raw.items():
        if isinstance(value, list):
            sections.append(f"### {key.replace('_', ' ').title()}\n\n" + _bullet_list(value, "None"))
        elif isinstance(value, dict):
            sections.append(f"### {key.replace('_', ' ').title()}\n\n" + _dict_table(value))
        else:
            sections.append(f"**{key.replace('_', ' ').title()}:** {value}")
    return "\n\n".join(sections) or "No details available."


def _infer_risks(module_name: str, raw: dict[str, Any]) -> list[dict[str, str]]:
    risks = []
    if module_name == "testing_intelligence":
        risks.append({"level": "Medium", "area": "Test coverage", "description": "Generated tests are not written until approved."})
    if module_name == "sql_assistant" and raw.get("analysis", {}).get("is_destructive"):
        risks.append({"level": "High", "area": "SQL safety", "description": "Destructive SQL detected and blocked."})
    if module_name == "code_impact_analyzer" and raw.get("confidence", 1) < 0.5:
        risks.append({"level": "Medium", "area": "Impact confidence", "description": "Low confidence requires manual review."})
    return risks or [{"level": "Low", "area": "Review", "description": "No critical risk detected by the MVP heuristics."}]


def _infer_recommendations(module_name: str, raw: dict[str, Any]) -> list[str]:
    common = ["Review the report with an engineer before applying changes.", "Use approval-gated patch workflow for modifications."]
    if module_name == "database_analyzer":
        return ["Validate keys and indexes against query patterns.", "Keep destructive SQL behind explicit approval.", *common]
    if module_name == "testing_intelligence":
        return ["Add tests for positive, negative, boundary, and security scenarios.", "Approve generated tests before writing files.", *common]
    if module_name == "jira_story_analyzer":
        return ["Confirm unclear acceptance criteria with product owner.", "Map requirement to code and database impact before patching.", *common]
    return common


def _risk_table(risks: list) -> str:
    normalized = []
    for risk in risks:
        if isinstance(risk, dict):
            normalized.append((risk.get("level", "Medium"), risk.get("area", "General"), risk.get("description", risk.get("reason", ""))))
        else:
            normalized.append(("Medium", "General", str(risk)))
    rows = ["| Level | Area | Description |", "| --- | --- | --- |"]
    for level, area, description in normalized:
        rows.append(f"| {level} | {area} | {description} |")
    return "\n".join(rows)


def _conclusion(module_name: str, raw: dict[str, Any]) -> str:
    if module_name == "patch_review":
        return "The patch is ready for human review. No file is changed until approval is submitted."
    if module_name == "testing_intelligence":
        return "Testing recommendations are ready for review and can be converted into approval-gated test file patches."
    return "This report is generated from internal structured data and presented in a human-readable format for review, planning, and approval."
