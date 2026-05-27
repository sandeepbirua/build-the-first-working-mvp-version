from __future__ import annotations

import uuid
from datetime import datetime, timezone

PROJECT_CONTEXTS: dict[str, dict] = {}
CHAT_HISTORY: dict[str, list[dict]] = {}


def save_project_context(scan: dict) -> dict:
    project_id = scan.get("project_id") or str(uuid.uuid4())
    scan["project_id"] = project_id
    scan["scanned_at"] = datetime.now(timezone.utc).isoformat()
    PROJECT_CONTEXTS[project_id] = scan
    CHAT_HISTORY.setdefault(project_id, [])
    return scan


def get_project_context(project_id: str) -> dict:
    if project_id not in PROJECT_CONTEXTS:
        raise KeyError(f"Project not scanned or expired: {project_id}")
    return PROJECT_CONTEXTS[project_id]


def add_chat_message(project_id: str, role: str, content: str) -> None:
    CHAT_HISTORY.setdefault(project_id, []).append(
        {"role": role, "content": content, "timestamp": datetime.now(timezone.utc).isoformat()}
    )


def get_chat_history(project_id: str) -> list[dict]:
    return CHAT_HISTORY.get(project_id, [])
