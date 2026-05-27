from __future__ import annotations

import difflib
import subprocess
from pathlib import Path


class GitDiffService:
    def diff(self, project_root: str, file_path: str, before: str = "", after: str = "") -> dict:
        root = Path(project_root).expanduser().resolve()
        target = Path(file_path).expanduser().resolve()
        if (root / ".git").exists():
            result = subprocess.run(["git", "diff", "--", str(target)], cwd=root, capture_output=True, text=True, timeout=10)
            return {"type": "git", "diff": result.stdout or result.stderr}
        manual = "\n".join(
            difflib.unified_diff(
                before.splitlines(),
                after.splitlines(),
                fromfile=f"a/{target.name}",
                tofile=f"b/{target.name}",
                lineterm="",
            )
        )
        return {"type": "manual", "diff": manual}
