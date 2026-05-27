from __future__ import annotations

from pathlib import Path

from app.core.security import ensure_within_root
from app.services.git_diff_service import GitDiffService
from app.tools.patch_tool import PATCH_STORE


class PatchApplyService:
    def approve(self, patch_id: str, project_root: str = "") -> dict:
        patch = self.get(patch_id)
        root = Path(project_root or Path(patch["file_path"]).anchor or ".").expanduser().resolve()
        if project_root:
            target = ensure_within_root(patch["file_path"], root)
        else:
            target = Path(patch["file_path"]).expanduser().resolve()
        before = target.read_text(encoding="utf-8", errors="ignore") if target.exists() else ""
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            backup_path = target.with_suffix(target.suffix + ".devpilot.bak")
            if target.exists():
                backup_path.write_text(before, encoding="utf-8")
            target.write_text(patch["proposed"], encoding="utf-8")
            after = target.read_text(encoding="utf-8", errors="ignore")
            patch["status"] = "applied"
            patch["applied"] = True
            patch["backupPath"] = str(backup_path) if backup_path.exists() else ""
            patch["applyResult"] = "File write succeeded."
            patch["actualDiff"] = GitDiffService().diff(str(root), str(target), before, after)
        except Exception as exc:
            patch["status"] = "failed"
            patch["applied"] = False
            patch["applyResult"] = str(exc)
        return patch

    def reject(self, patch_id: str) -> dict:
        patch = self.get(patch_id)
        patch["status"] = "rejected"
        patch["applied"] = False
        return patch

    def get(self, patch_id: str) -> dict:
        if patch_id not in PATCH_STORE:
            raise KeyError(f"Patch not found: {patch_id}")
        return PATCH_STORE[patch_id]
