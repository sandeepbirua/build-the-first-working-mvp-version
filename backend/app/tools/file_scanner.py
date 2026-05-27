from __future__ import annotations

import re
from collections import Counter, defaultdict
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    "bin",
    "obj",
    "__pycache__",
    ".next",
    ".idea",
    ".vscode",
}

LANGUAGE_BY_EXT = {
    ".py": "Python",
    ".cs": "C#",
    ".java": "Java",
    ".js": "JavaScript",
    ".jsx": "React",
    ".ts": "TypeScript",
    ".tsx": "React TypeScript",
    ".go": "Go",
    ".rb": "Ruby",
    ".php": "PHP",
    ".sql": "SQL",
}

LAYER_KEYWORDS = {
    "Controllers": ("controller", "routes", "endpoint", "api"),
    "Services": ("service", "manager", "handler"),
    "Repositories": ("repository", "repo", "dao"),
    "DTOs": ("dto", "request", "response", "contract"),
    "Entities": ("entity", "model", "domain"),
    "Middleware": ("middleware", "filter", "interceptor"),
    "Config": ("config", "settings", "options"),
    "Tests": ("test", "tests", "spec", "__tests__"),
}

ENTRYPOINT_NAMES = {
    "main.py",
    "app.py",
    "Program.cs",
    "Startup.cs",
    "index.js",
    "server.js",
    "app.js",
    "main.ts",
    "index.ts",
    "package.json",
    "pom.xml",
    "build.gradle",
}

FRAMEWORK_HINTS = {
    "FastAPI": ("fastapi", "uvicorn"),
    "Django": ("django",),
    "Flask": ("flask",),
    "ASP.NET Core": ("Microsoft.AspNetCore", "WebApplication.CreateBuilder"),
    "Entity Framework Core": ("DbContext", "DbSet<", "UseSqlServer", "UseNpgsql"),
    "Spring Boot": ("spring-boot", "@SpringBootApplication"),
    "React": ("react", "vite", "next"),
    "Angular": ("@angular/core",),
    "Express": ("express",),
}


def scan_project(path: str) -> dict:
    root = Path(path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Project path does not exist or is not a directory: {root}")

    files: list[Path] = []
    for item in root.rglob("*"):
        if any(part in IGNORED_DIRS for part in item.parts):
            continue
        if item.is_file():
            files.append(item)

    language_counts = Counter(LANGUAGE_BY_EXT.get(file.suffix, "Other") for file in files)
    layer_matches: dict[str, list[str]] = defaultdict(list)
    entry_points: list[str] = []
    db_references: list[dict] = []
    connection_strings: list[dict] = []
    analyzed_files: list[dict] = []
    framework_evidence = Counter()
    dependency_flow = []

    for file in files:
        relative = str(file.relative_to(root))
        lowered = relative.lower()
        if file.name in ENTRYPOINT_NAMES:
            entry_points.append(relative)
        for layer, keywords in LAYER_KEYWORDS.items():
            if any(keyword in lowered for keyword in keywords):
                layer_matches[layer].append(relative)
        sample = _safe_read(file)
        symbols = _extract_symbols(sample, file.suffix)
        if symbols["classes"] or symbols["methods"]:
            analyzed_files.append(
                {
                    "file": relative,
                    "purpose": _infer_purpose(relative, sample),
                    "classes": symbols["classes"][:15],
                    "methods": symbols["methods"][:25],
                }
            )
        for framework, hints in FRAMEWORK_HINTS.items():
            if any(hint.lower() in sample.lower() or hint.lower() in lowered for hint in hints):
                framework_evidence[framework] += 1
        if any(token in sample.lower() for token in ("select ", "insert ", "update ", "delete ", "dbcontext", "storedprocedure", "exec ")):
            db_references.append({"file": relative, "signals": _db_signals(sample)})
        connection_strings.extend(_connection_strings(relative, sample, root))

    for source, target in (("Controllers", "Services"), ("Services", "Repositories"), ("Repositories", "Database")):
        if layer_matches.get(source) and (target == "Database" or layer_matches.get(target)):
            dependency_flow.append(f"{source} -> {target}")

    return {
        "root": str(root),
        "file_count": len(files),
        "languages": language_counts.most_common(),
        "frameworks": [name for name, _ in framework_evidence.most_common()],
        "layers": {layer: values[:25] for layer, values in layer_matches.items()},
        "entry_points": entry_points[:25],
        "dependency_flow": dependency_flow or ["Insufficient layer evidence; review entry points and imports."],
        "db_references": db_references[:50],
        "connection_strings": connection_strings[:30],
        "analyzed_files": analyzed_files[:120],
        "config_files": [str(file.relative_to(root)) for file in files if _is_config_file(file)][:40],
        "architecture_summary": _summary(language_counts, framework_evidence, layer_matches),
        "tree": _tree(root, files[:400]),
    }


def _safe_read(file: Path) -> str:
    if file.stat().st_size > 300_000:
        return ""
    try:
        return file.read_text(encoding="utf-8", errors="ignore")[:20_000]
    except OSError:
        return ""


def _db_signals(text: str) -> list[str]:
    lowered = text.lower()
    return [signal for signal in ("select", "insert", "update", "delete", "dbcontext", "dbset", "exec", "storedprocedure") if signal in lowered]


def _extract_symbols(text: str, suffix: str) -> dict[str, list[str]]:
    if not text:
        return {"classes": [], "methods": []}
    classes: list[str] = []
    methods: list[str] = []
    if suffix == ".py":
        classes = re.findall(r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)", text, flags=re.M)
        methods = re.findall(r"^\s*(?:async\s+def|def)\s+([A-Za-z_][A-Za-z0-9_]*)", text, flags=re.M)
    elif suffix in {".cs", ".java", ".ts", ".tsx", ".js", ".jsx"}:
        classes = re.findall(r"\b(?:class|interface|record)\s+([A-Za-z_][A-Za-z0-9_]*)", text)
        methods = re.findall(r"\b(?:public|private|protected|async|static|\s)+[<>\w\[\],\s]+\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", text)
        methods.extend(re.findall(r"\b(?:function|const)\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:=|\()", text))
    return {"classes": sorted(set(classes)), "methods": sorted(set(methods))}


def _infer_purpose(relative_path: str, text: str) -> str:
    lowered = relative_path.lower()
    if "controller" in lowered or "routes" in lowered:
        return "Handles inbound API/UI requests and delegates workflow execution."
    if "service" in lowered or "manager" in lowered:
        return "Coordinates business logic and orchestration."
    if "repository" in lowered or "dao" in lowered:
        return "Encapsulates data access or persistence operations."
    if "config" in lowered or "settings" in lowered:
        return "Defines runtime configuration or environment-specific behavior."
    if "test" in lowered or "spec" in lowered:
        return "Validates behavior through automated tests."
    if any(token in text.lower() for token in ("select ", "dbcontext", "dbset", "exec ")):
        return "Contains database interaction signals."
    return "General project source or support file."


def _is_config_file(file: Path) -> bool:
    name = file.name.lower()
    return name in {"appsettings.json", "package.json", "pyproject.toml", "requirements.txt", "pom.xml", "build.gradle", ".env", "vite.config.ts"} or "config" in name


def _connection_strings(relative_path: str, text: str, root: Path) -> list[dict]:
    if not text:
        return []
    patterns = [
        r"(?:ConnectionStrings?[:\w\"'\s{}.,-]*?)(?:DefaultConnection|Database|DbConnection|ConnectionString)[\"'\s:=]+([^\"'\n\r]+)",
        r"(Server\s*=[^\"'\n\r;]+(?:;[^\"'\n\r]+)+)",
        r"(Data Source\s*=[^\"'\n\r;]+(?:;[^\"'\n\r]+)*)",
        r"(sqlite:\/\/\/[^\"'\n\r]+)",
        r"([\w./\\:-]+\.sqlite3?|[\w./\\:-]+\.db)",
    ]
    found = []
    for pattern in patterns:
        for match in re.findall(pattern, text, flags=re.I):
            value = match.strip().strip(",")
            if len(value) < 3:
                continue
            dialect = _connection_dialect(value)
            sqlite_path = _resolve_sqlite_path(value, root) if dialect == "sqlite" else ""
            found.append(
                {
                    "file": relative_path,
                    "dialect": dialect,
                    "value": _redact_connection_string(value),
                    "sqlite_path": sqlite_path,
                    "usable_for_schema": bool(sqlite_path),
                }
            )
    return found


def _connection_dialect(value: str) -> str:
    lowered = value.lower()
    if ".db" in lowered or ".sqlite" in lowered or "sqlite" in lowered or "data source=" in lowered:
        return "sqlite"
    if "host=" in lowered and "port=5432" in lowered:
        return "postgresql"
    if "server=" in lowered:
        return "sqlserver"
    if "mysql" in lowered:
        return "mysql"
    return "unknown"


def _resolve_sqlite_path(value: str, root: Path) -> str:
    cleaned = value.replace("sqlite:///", "").strip()
    if "=" in cleaned:
        cleaned = cleaned.split("=", 1)[1].split(";", 1)[0].strip()
    candidate = Path(cleaned)
    if not candidate.is_absolute():
        candidate = root / candidate
    return str(candidate.resolve()) if candidate.exists() else ""


def _redact_connection_string(value: str) -> str:
    return re.sub(r"(?i)(password|pwd|user id|uid|token|secret)\s*=\s*[^;]+", r"\1=***REDACTED***", value)


def _summary(language_counts: Counter, framework_evidence: Counter, layers: dict[str, list[str]]) -> str:
    language = language_counts.most_common(1)[0][0] if language_counts else "Unknown"
    frameworks = ", ".join(name for name, _ in framework_evidence.most_common(3)) or "framework not yet detected"
    detected_layers = ", ".join(layer for layer, items in layers.items() if items) or "few explicit layers"
    return f"Primary language appears to be {language}. Detected {frameworks}. Architecture evidence shows {detected_layers}."


def _tree(root: Path, files: list[Path]) -> list[str]:
    lines = []
    for file in files[:150]:
        depth = len(file.relative_to(root).parts) - 1
        lines.append(f"{'  ' * depth}{file.name}")
    return lines
