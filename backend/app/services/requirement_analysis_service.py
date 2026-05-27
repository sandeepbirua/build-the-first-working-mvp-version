from __future__ import annotations

from app.services.file_search_service import FileSearchService


class RequirementAnalysisService:
    def analyze(self, scan: dict, requirement: str, target_file: str = "") -> dict:
        impacted = FileSearchService().search(scan, requirement)
        selected = None
        if target_file:
            selected = next((item for item in impacted if item["filePath"] == target_file or item["relativePath"] == target_file), None)
            if not selected:
                selected = {"filePath": target_file, "relativePath": target_file, "confidence": 0.95, "reason": "User selected target file."}
        elif impacted and impacted[0]["confidence"] >= 0.45:
            selected = impacted[0]
        needs_clarification = not selected
        return {
            "requirementUnderstanding": _understand(requirement),
            "impactedFiles": impacted,
            "selectedFile": selected,
            "recommendedApproach": _approach(requirement, selected),
            "needsClarification": needs_clarification,
            "clarificationQuestion": "" if not needs_clarification else "I could not confidently identify the target file. Please select or enter the file path to change.",
            "testSuggestions": [
                "Add or update a focused UI/component test for the changed behavior.",
                "Run existing tests after approval.",
                "Manually verify the affected workflow in the browser.",
            ],
        }


def _understand(requirement: str) -> str:
    return f"DevPilot understands the request as: {requirement.strip()}. The change should be made in the most relevant existing project file and reviewed before applying."


def _approach(requirement: str, selected: dict | None) -> str:
    if not selected:
        return "Find the exact target file first, then generate a small patch based on the existing code style."
    return f"Update `{selected['relativePath']}` with a minimal, reviewable change that preserves the existing component structure and improves the requested behavior."
