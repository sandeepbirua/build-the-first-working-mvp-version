from app.core.config import get_settings
from app.tools.patch_tool import decide_patch, list_patches


class HumanApprovalAgent:
    def decide(self, patch_id: str, decision: str, edited_content: str = "") -> dict:
        return decide_patch(patch_id, decision, edited_content, get_settings().allowed_write_root)

    def history(self) -> dict:
        return list_patches()
