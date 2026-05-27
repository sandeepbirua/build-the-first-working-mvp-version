class JiraCommentAgent:
    def draft(self, jira: dict, impact: dict, schema: dict) -> dict:
        db = ", ".join(table.get("table", table.get("name", "")) for table in impact.get("impacted_tables", []) or schema.get("tables", [])[:5]) or "none confirmed"
        files = ", ".join(item["file"] for item in impact.get("impacted_files", [])[:8]) or "pending code scan"
        body = (
            "Requirement understood.\n\n"
            f"Technical analysis completed for: {jira.get('business_requirement', 'provided story')}.\n"
            f"Impacted files/modules: {files}\n"
            f"DB impact: {db}\n"
            "Proposed solution: generate a minimal patch, review diff, and apply only after approval.\n"
            "Testing notes: unit, integration, edge case, and regression tests recommended.\n"
            "Status: pending human approval."
        )
        return {"comment": body, "requires_approval_to_post": True}
