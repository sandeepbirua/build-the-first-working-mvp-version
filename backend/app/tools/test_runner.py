from __future__ import annotations

import subprocess
from pathlib import Path


def discover_test_command(project_path: str, scan: dict | None = None) -> dict:
    root = Path(project_path or (scan or {}).get("root", "")).expanduser().resolve()
    if not root.exists():
        return {"has_tests": False, "reason": "Project path does not exist.", "command": []}
    test_files = _find_test_files(root)
    if not test_files:
        return {"has_tests": False, "reason": "No test files were found.", "command": [], "test_files": []}
    command = _command_for_project(root, test_files)
    return {"has_tests": bool(command), "reason": "Existing tests detected.", "command": command, "test_files": [str(path.relative_to(root)) for path in test_files[:50]]}


def run_project_tests(project_path: str, scan: dict | None = None, approved: bool = False) -> dict:
    discovery = discover_test_command(project_path, scan)
    if not discovery["has_tests"]:
        return {**discovery, "executed": False, "output": "No tests found. Generate test cases before execution."}
    if not approved:
        return {**discovery, "executed": False, "output": "Test execution requires user approval from the UI."}
    root = Path(project_path or (scan or {}).get("root", "")).expanduser().resolve()
    result = subprocess.run(discovery["command"], cwd=root, capture_output=True, text=True, timeout=120)
    return {
        **discovery,
        "executed": True,
        "exit_code": result.returncode,
        "passed": result.returncode == 0,
        "output": (result.stdout + "\n" + result.stderr)[-12000:],
    }


def _find_test_files(root: Path) -> list[Path]:
    patterns = ["test_*.py", "*_test.py", "*.Tests.csproj", "*Test.java", "*.spec.ts", "*.test.ts", "*.spec.js", "*.test.js"]
    files: list[Path] = []
    ignored = {".git", "node_modules", ".venv", "venv", "dist", "build", "bin", "obj"}
    for pattern in patterns:
        for path in root.rglob(pattern):
            if any(part in ignored for part in path.parts):
                continue
            files.append(path)
    return sorted(set(files))


def _command_for_project(root: Path, test_files: list[Path]) -> list[str]:
    names = " ".join(path.name.lower() for path in test_files)
    if "package.json" in {path.name for path in root.iterdir() if path.is_file()} and any(token in names for token in (".test.", ".spec.")):
        return ["npm", "test"]
    if any(path.suffix == ".py" for path in test_files):
        return ["python", "-m", "pytest"]
    if any(path.name.endswith(".Tests.csproj") for path in test_files):
        return ["dotnet", "test"]
    if (root / "pom.xml").exists():
        return ["mvn", "test"]
    if (root / "build.gradle").exists() or (root / "gradlew").exists():
        return ["gradle", "test"]
    return []
