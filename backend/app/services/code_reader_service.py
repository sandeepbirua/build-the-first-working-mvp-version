from pathlib import Path

from app.core.security import ensure_within_root


class CodeReaderService:
    def read_file(self, project_root: str, file_path: str) -> dict:
        root = Path(project_root).expanduser().resolve()
        target = Path(file_path)
        if not target.is_absolute():
            target = root / target
        target = ensure_within_root(target, root)
        if not target.exists() or not target.is_file():
            raise FileNotFoundError(str(target))
        return {
            "path": str(target),
            "relative_path": str(target.relative_to(root)),
            "content": target.read_text(encoding="utf-8", errors="ignore"),
        }
