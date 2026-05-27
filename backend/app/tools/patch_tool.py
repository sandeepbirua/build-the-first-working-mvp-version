from __future__ import annotations

import difflib
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.core.security import ensure_within_root

PATCH_STORE: dict[str, dict] = {}
PATCH_HISTORY: list[dict] = []


def create_patch(file_path: str, original: str, proposed: str, instructions: str) -> dict:
    patch_id = str(uuid.uuid4())
    diff = "\n".join(
        difflib.unified_diff(
            original.splitlines(),
            proposed.splitlines(),
            fromfile=f"a/{Path(file_path).name}",
            tofile=f"b/{Path(file_path).name}",
            lineterm="",
        )
    )
    patch = {
        "id": patch_id,
        "file_path": file_path,
        "instructions": instructions,
        "original": original,
        "proposed": proposed,
        "diff": diff,
        "risk": "medium" if len(diff.splitlines()) > 40 else "low",
        "rollback_note": "Revert the approved change using Git or restore the previous content shown in the patch preview.",
        "status": "pending_approval",
        "applied": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    PATCH_STORE[patch_id] = patch
    return patch


def decide_patch(patch_id: str, decision: str, edited_content: str, allowed_root: str | Path) -> dict:
    if patch_id not in PATCH_STORE:
        raise ValueError("Patch not found")
    patch = PATCH_STORE[patch_id]
    if decision == "rejected":
        patch["status"] = "rejected"
        _history(patch, "rejected")
        return patch
    content = edited_content if decision == "edited" and edited_content else patch["proposed"]
    target = ensure_within_root(patch["file_path"], allowed_root)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    patch["status"] = "applied"
    patch["applied_at"] = datetime.now(timezone.utc).isoformat()
    _history(patch, "applied")
    return patch


def list_patches() -> dict:
    return {"pending": list(PATCH_STORE.values()), "history": PATCH_HISTORY}


def _history(patch: dict, action: str) -> None:
    PATCH_HISTORY.append(
        {
            "patch_id": patch["id"],
            "file_path": patch["file_path"],
            "action": action,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
