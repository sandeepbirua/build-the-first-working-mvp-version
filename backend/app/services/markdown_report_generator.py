from __future__ import annotations

from datetime import datetime

REPORT_SECTIONS = [
    "Executive Summary",
    "Project Overview",
    "Technology Stack Detection",
    "Folder Structure Explanation",
    "Architecture Layer Analysis",
    "Entry Point Analysis",
    "API/Controller Analysis",
    "Service Layer Analysis",
    "Repository/Data Access Analysis",
    "Database Usage Analysis",
    "Configuration Analysis",
    "Dependency Injection Analysis",
    "External Integration Analysis",
    "Business Capability Analysis",
    "Code Quality Observations",
    "Security Observations",
    "Testing Coverage Summary",
    "Risk Areas",
    "Improvement Recommendations",
    "Final Conclusion",
]


def generate_markdown_report(scan: dict) -> str:
    layers = scan.get("layers", {})
    analyzed_files = scan.get("analyzed_files", [])
    lines = [
        "# DevPilot AI Project Scan Report",
        "",
        f"**Project Root:** `{scan.get('root', 'unknown')}`  ",
        f"**Project ID:** `{scan.get('project_id', 'not stored')}`  ",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  ",
        "",
        "## 1. Executive Summary",
        "",
        scan.get("architecture_summary", "The scanner could not derive an architecture summary from the available files."),
        "",
        f"The scan inspected **{scan.get('file_count', 0)} files** and identified **{len(scan.get('frameworks', []))} framework signals**. The report below converts raw scanner telemetry into a document-style engineering assessment suitable for architecture review, onboarding, and implementation planning.",
        "",
        "## 2. Project Overview",
        "",
        "| Attribute | Value |",
        "| --- | --- |",
        f"| Root | `{scan.get('root', '')}` |",
        f"| Files scanned | {scan.get('file_count', 0)} |",
        f"| Entry points | {len(scan.get('entry_points', []))} |",
        f"| Database references | {len(scan.get('db_references', []))} |",
        f"| Config files | {len(scan.get('config_files', []))} |",
        "",
        "The project appears to follow the layer signals shown in the sections below. Missing layers are called out explicitly because absence is often as important as presence in enterprise review.",
        "",
        "## 3. Technology Stack Detection",
        "",
        _table(["Technology", "Evidence Count / Signal"], scan.get("languages", []), empty="No language signals were detected."),
        "",
        "**Framework signals:** " + (", ".join(scan.get("frameworks", [])) or "No framework detected from package/config/source hints."),
        "",
        "## 4. Folder Structure Explanation",
        "",
        "The following structure is a trimmed view of the scanned project. It highlights layout, ownership boundaries, and likely module separation.",
        "",
        "```text",
        *scan.get("tree", ["No folder tree available."]),
        "```",
        "",
        "## 5. Architecture Layer Analysis",
        "",
        _layer_table(layers),
        "",
        "Architecture observation: " + _architecture_observation(layers),
        "",
        "## 6. Entry Point Analysis",
        "",
        _list_or_missing(scan.get("entry_points", []), "No entry point file was detected. Add or document startup files such as `main.py`, `Program.cs`, `server.js`, or framework bootstrap files."),
        "",
        "Entry point purpose: these files usually define application startup, dependency registration, middleware, routing, and runtime configuration.",
        "",
        "## 7. API/Controller Analysis",
        "",
        _files_for_layer(layers, analyzed_files, "Controllers", "No controller/API layer was detected by naming convention."),
        "",
        "## 8. Service Layer Analysis",
        "",
        _files_for_layer(layers, analyzed_files, "Services", "No service layer was detected. Business logic may be embedded in controllers, scripts, or repository classes."),
        "",
        "## 9. Repository/Data Access Analysis",
        "",
        _files_for_layer(layers, analyzed_files, "Repositories", "No repository/DAO layer was detected. Data access may be direct, hidden behind framework conventions, or absent."),
        "",
        "## 10. Database Usage Analysis",
        "",
        _db_reference_table(scan.get("db_references", [])),
        "",
        "Detected database usage should be reviewed for SQL injection protection, transaction boundaries, connection handling, and read/write approval controls.",
        "",
        "## 11. Configuration Analysis",
        "",
        _list_or_missing(scan.get("config_files", []), "No configuration files were detected. Confirm how environments, secrets, and runtime options are managed."),
        "",
        "Configuration files should avoid committed secrets and should separate local, staging, and production settings.",
        "",
        "## 12. Dependency Injection Analysis",
        "",
        _dependency_injection(scan),
        "",
        "## 13. External Integration Analysis",
        "",
        _external_integration(scan),
        "",
        "## 14. Business Capability Analysis",
        "",
        _business_capability(scan),
        "",
        "## 15. Code Quality Observations",
        "",
        _code_quality(scan),
        "",
        "## 16. Security Observations",
        "",
        _security_observations(scan),
        "",
        "## 17. Testing Coverage Summary",
        "",
        _testing_summary(layers),
        "",
        "## 18. Risk Areas",
        "",
        _risk_areas(scan),
        "",
        "## 19. Improvement Recommendations",
        "",
        _recommendations(scan),
        "",
        "## 20. Final Conclusion",
        "",
        "DevPilot AI generated this report from structured scanner telemetry. The project can now be reviewed as a human-readable engineering document while the original JSON remains available internally for agents, impact analysis, testing intelligence, and approval-gated patch generation.",
        "",
    ]
    return "\n".join(lines)


def _table(headers: list[str], rows: list, empty: str) -> str:
    if not rows:
        return empty
    body = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        if isinstance(row, (list, tuple)):
            body.append("| " + " | ".join(str(item) for item in row) + " |")
        else:
            body.append(f"| {row} |  |")
    return "\n".join(body)


def _layer_table(layers: dict) -> str:
    if not layers:
        return "No explicit architecture layers were detected."
    rows = ["| Layer | Files Detected | Representative Files |", "| --- | ---: | --- |"]
    for layer, files in layers.items():
        sample = "<br>".join(f"`{file}`" for file in files[:8]) or "None"
        rows.append(f"| {layer} | {len(files)} | {sample} |")
    return "\n".join(rows)


def _list_or_missing(items: list, missing: str) -> str:
    if not items:
        return missing
    return "\n".join(f"- `{item}`" for item in items[:30])


def _files_for_layer(layers: dict, analyzed_files: list[dict], layer: str, missing: str) -> str:
    files = layers.get(layer, [])
    if not files:
        return missing
    rows = ["| File | Classes | Methods | Purpose |", "| --- | --- | --- | --- |"]
    by_file = {item["file"]: item for item in analyzed_files}
    for file in files[:20]:
        meta = by_file.get(file, {})
        rows.append(
            f"| `{file}` | {', '.join(meta.get('classes', [])) or 'Not detected'} | {', '.join(meta.get('methods', [])[:8]) or 'Not detected'} | {meta.get('purpose', 'Layer file detected by path/name.')} |"
        )
    return "\n".join(rows)


def _db_reference_table(refs: list[dict]) -> str:
    if not refs:
        return "No database tables, stored procedures, raw SQL, DbContext, or repository SQL signals were detected."
    rows = ["| File | Signals | Observation |", "| --- | --- | --- |"]
    for ref in refs[:30]:
        signals = ", ".join(ref.get("signals", []))
        rows.append(f"| `{ref.get('file')}` | {signals} | Review query ownership, parameterization, and transaction behavior. |")
    return "\n".join(rows)


def _architecture_observation(layers: dict) -> str:
    if layers.get("Controllers") and layers.get("Services") and layers.get("Repositories"):
        return "The project shows a conventional enterprise layering pattern from API/controller to service to repository/data access."
    if layers.get("Controllers") and not layers.get("Services"):
        return "Controllers are present but services are not clearly detected, which can indicate business logic living too close to transport concerns."
    return "Layering is partially detected. Confirm module boundaries with maintainers and architecture documentation."


def _dependency_injection(scan: dict) -> str:
    frameworks = " ".join(scan.get("frameworks", [])).lower()
    files = " ".join(scan.get("entry_points", []) + scan.get("config_files", [])).lower()
    if "asp.net" in frameworks or "fastapi" in frameworks or "spring" in frameworks:
        return "Framework signals suggest dependency injection or dependency registration may be available. Review startup/entry point files for service registration and lifecycle management."
    if "program.cs" in files or "startup.cs" in files:
        return "Startup files suggest dependency registration should be reviewed for service lifetimes and interface boundaries."
    return "No explicit dependency injection evidence was detected. Consider introducing constructor injection or framework-native providers for testability."


def _external_integration(scan: dict) -> str:
    candidates = [item for item in scan.get("analyzed_files", []) if any(word in item["file"].lower() for word in ("client", "gateway", "integration", "http", "api"))]
    if not candidates:
        return "No obvious external integration layer was detected. Confirm whether integrations are hidden in services, repositories, or configuration."
    return _table(["File", "Purpose"], [(item["file"], item["purpose"]) for item in candidates[:20]], "No integrations detected.")


def _business_capability(scan: dict) -> str:
    layers = scan.get("layers", {})
    if layers.get("Controllers") or layers.get("Services"):
        return "Business capability appears to be expressed through API/controller endpoints delegating into service-oriented workflow code. Use Jira story analysis with this scan to map requirements to exact modules and database impact."
    return "Business capability cannot be confidently inferred from structure alone. Add Jira story context, API specs, or domain documentation for richer mapping."


def _code_quality(scan: dict) -> str:
    notes = []
    if scan.get("file_count", 0) > 500:
        notes.append("Large project size detected; consider module-level ownership and bounded contexts.")
    if not scan.get("layers", {}).get("Tests"):
        notes.append("No test layer was detected, which increases regression risk.")
    if not scan.get("entry_points"):
        notes.append("No clear startup entry point was detected, which can slow onboarding.")
    notes.append("Review naming consistency, error handling, logging, async boundaries, and separation of concerns before major changes.")
    return "\n".join(f"- {note}" for note in notes)


def _security_observations(scan: dict) -> str:
    notes = ["Validate that secrets are stored outside source code and redacted from logs."]
    if scan.get("db_references"):
        notes.append("Database access was detected; verify parameterized queries and least-privilege credentials.")
    if scan.get("layers", {}).get("Controllers"):
        notes.append("API/controller files were detected; review authentication, authorization, input validation, and rate limiting.")
    return "\n".join(f"- {note}" for note in notes)


def _testing_summary(layers: dict) -> str:
    tests = layers.get("Tests", [])
    if not tests:
        return "**No test project found.** Add unit, integration, API, and regression tests around services, controllers, repositories, validation, and database behavior."
    return f"Detected **{len(tests)}** test-related files or folders.\n\n" + _list_or_missing(tests, "")


def _risk_areas(scan: dict) -> str:
    risks = []
    if not scan.get("layers", {}).get("Tests"):
        risks.append(("High", "Missing test layer", "Regression risk is elevated until automated coverage is added."))
    if scan.get("db_references"):
        risks.append(("Medium", "Database coupling", "SQL/data access references require review for safety and performance."))
    if not scan.get("config_files"):
        risks.append(("Medium", "Configuration opacity", "Environment behavior may be difficult to audit."))
    if not risks:
        risks.append(("Low", "No major structural risk detected", "Continue with targeted code review before changes."))
    return _table(["Risk", "Area", "Reason"], risks, "No risks detected.")


def _recommendations(scan: dict) -> str:
    recs = scan.get("refactoring", {}).get("suggestions", [])
    if not recs:
        recs = [
            "Add architecture documentation for startup, request flow, persistence, and external integrations.",
            "Create approval-gated patches for changes and pair them with regression tests.",
            "Add code-to-database mapping for high-risk business workflows.",
        ]
    return "\n".join(f"- {rec}" for rec in recs)
