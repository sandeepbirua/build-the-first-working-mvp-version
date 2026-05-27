import re


class JiraStoryAgent:
    def analyze(self, story: str) -> dict:
        lines = [line.strip("-* \t") for line in story.splitlines() if line.strip()]
        acceptance = [line for line in lines if re.search(r"\b(given|when|then|should|must|acceptance|criteria)\b", line, re.I)]
        requirement = lines[0] if lines else "No story text provided."
        modules = sorted(set(re.findall(r"\b(?:API|UI|DB|database|service|controller|repository|auth|payment|order|user|reporting)\b", story, re.I)))
        edge_cases = [
            "Missing or invalid input",
            "Unauthorized user",
            "Duplicate request or retry",
            "Empty result set",
            "Downstream service/database unavailable",
        ]
        test_cases = [
            "Happy path meets acceptance criteria",
            "Validation failure returns clear error",
            "Permission boundary is enforced",
            "Regression scenario for impacted modules",
        ]
        developer_notes = [
            "Confirm API contract and persistence impact before implementation.",
            "Add observability around failure paths.",
            "Keep patch behind human approval and include rollback note.",
        ]
        return {
            "business_requirement": requirement,
            "acceptance_criteria": acceptance or ["Acceptance criteria not explicitly found; derive with product owner."],
            "impacted_modules": modules or ["To be inferred from project scan and architecture map."],
            "edge_cases": edge_cases,
            "test_cases": test_cases,
            "developer_notes": developer_notes,
            "jira_comment_draft": self.comment(requirement, modules, test_cases),
        }

    def comment(self, requirement: str, modules: list[str], tests: list[str]) -> str:
        impacted = ", ".join(modules) if modules else "pending project scan"
        return (
            "Requirement understood and initial technical analysis completed.\n\n"
            f"Business requirement: {requirement}\n"
            f"Impacted files/modules: {impacted}\n"
            "DB impact: pending schema/code-to-DB mapping confirmation.\n"
            "Proposed solution: implement the smallest approved code patch with tests and rollback notes.\n"
            f"Testing notes: {'; '.join(tests)}\n"
            "Status: pending human approval for generated changes."
        )
