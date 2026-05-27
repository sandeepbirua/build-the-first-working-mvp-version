from __future__ import annotations

from pathlib import Path

from app.services.code_reader_service import CodeReaderService
from app.services.requirement_analysis_service import RequirementAnalysisService
from app.tools.patch_tool import create_patch


class CodePatchService:
    def generate_patch(self, scan: dict, requirement: str, target_file: str = "") -> dict:
        analysis = RequirementAnalysisService().analyze(scan, requirement, target_file)
        if analysis["needsClarification"] or not analysis.get("selectedFile"):
            return {
                "status": "draft",
                "needsClarification": True,
                **analysis,
            }
        root = scan["root"]
        selected = analysis["selectedFile"]
        file_data = CodeReaderService().read_file(root, selected["filePath"])
        proposed = _propose(file_data["content"], file_data["relative_path"], requirement)
        patch = create_patch(file_data["path"], file_data["content"], proposed, requirement)
        patch["status"] = "pending_approval"
        patch["requirementUnderstanding"] = analysis["requirementUnderstanding"]
        patch["impactedFiles"] = analysis["impactedFiles"]
        patch["recommendedApproach"] = analysis["recommendedApproach"]
        patch["explanation"] = f"Prepared a patch for `{file_data['relative_path']}` using the existing file content as context."
        patch["testSuggestions"] = analysis["testSuggestions"]
        return patch


def _propose(original: str, relative_path: str, requirement: str) -> str:
    suffix = Path(relative_path).suffix.lower()
    if suffix in {".tsx", ".jsx", ".ts", ".js"}:
        return _propose_frontend(original, requirement)
    if suffix in {".css", ".scss"}:
        return original.rstrip() + "\n\n/* DevPilot AI: visual refinement for requirement\n   " + requirement + "\n*/\n.login, .login-page, .auth-form {\n  transition: all 180ms ease;\n}\n"
    comment = _comment_for_suffix(suffix)
    return original.rstrip() + f"\n\n{comment} DevPilot AI proposed change for requirement: {requirement}\n"


def _propose_frontend(original: str, requirement: str) -> str:
    marker = "DevPilot AI proposed change"
    if marker in original:
        return original
    if "className=" in original:
        return original.rstrip() + (
            "\n\n// DevPilot AI proposed change\n"
            f"// Requirement: {requirement}\n"
            "// Review the login UI classes above and consider adding smoother spacing, focus states, loading state, and clearer validation messaging.\n"
        )
    return original.rstrip() + (
        "\n\n// DevPilot AI proposed change\n"
        f"// Requirement: {requirement}\n"
        "export const devPilotLoginUxChecklist = [\n"
        "  'Add clear validation feedback',\n"
        "  'Add loading and disabled states for submit action',\n"
        "  'Improve spacing, focus rings, and error readability',\n"
        "];\n"
    )


def _comment_for_suffix(suffix: str) -> str:
    if suffix in {".cs", ".java", ".js", ".ts", ".tsx", ".jsx"}:
        return "//"
    if suffix in {".html", ".xml"}:
        return "<!--"
    return "#"
