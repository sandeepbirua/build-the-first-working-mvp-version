from pathlib import Path


def read_text_file(path: str, limit: int = 80_000) -> str:
    target = Path(path).expanduser().resolve()
    return target.read_text(encoding="utf-8", errors="ignore")[:limit]
