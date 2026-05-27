import subprocess
from pathlib import Path


def git_diff(path: str) -> str:
    target = Path(path).expanduser().resolve()
    repo = target if target.is_dir() else target.parent
    try:
        result = subprocess.run(["git", "diff", "--", str(target)], cwd=repo, capture_output=True, text=True, timeout=10)
        return result.stdout or result.stderr
    except Exception as exc:
        return f"Git diff unavailable: {exc}"
