from __future__ import annotations

import re
from pathlib import Path

from app.tools.file_scanner import IGNORED_DIRS

SYNONYMS = {
    "login": ["login", "signin", "sign-in", "auth", "account", "session"],
    "page": ["page", "component", "view", "screen", "form"],
    "design": ["css", "style", "class", "layout", "theme"],
    "fluent": ["smooth", "modern", "polish", "ux", "ui"],
}

CODE_EXTENSIONS = {".py", ".cs", ".java", ".js", ".jsx", ".ts", ".tsx", ".html", ".css", ".scss", ".vue", ".svelte"}


class FileSearchService:
    def search(self, scan: dict, query: str, limit: int = 12) -> list[dict]:
        root = Path(scan.get("root", "")).expanduser().resolve()
        if not root.exists():
            return []
        terms = _terms(query)
        candidates = []
        for path in root.rglob("*"):
            if any(part in IGNORED_DIRS for part in path.parts) or not path.is_file() or path.suffix.lower() not in CODE_EXTENSIONS:
                continue
            if path.stat().st_size > 500_000:
                continue
            rel = str(path.relative_to(root))
            text = path.read_text(encoding="utf-8", errors="ignore")[:80_000]
            score, reasons = _score(rel, text, terms)
            if score > 0:
                candidates.append(
                    {
                        "filePath": str(path),
                        "relativePath": rel,
                        "confidence": min(0.98, round(score / 12, 2)),
                        "reason": "; ".join(reasons[:4]),
                    }
                )
        return sorted(candidates, key=lambda item: item["confidence"], reverse=True)[:limit]


def _terms(query: str) -> list[str]:
    base = [term.lower() for term in re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", query)]
    expanded = set(base)
    for term in base:
        expanded.update(SYNONYMS.get(term, []))
    return sorted(expanded)


def _score(relative_path: str, text: str, terms: list[str]) -> tuple[int, list[str]]:
    lowered_path = relative_path.lower()
    lowered_text = text.lower()
    score = 0
    reasons = []
    for term in terms:
        if term in lowered_path:
            score += 5
            reasons.append(f"path matches '{term}'")
        count = lowered_text.count(term)
        if count:
            score += min(4, count)
            reasons.append(f"content mentions '{term}'")
    if any(token in lowered_path for token in ("component", "page", "view", "screen")):
        score += 1
    return score, reasons
