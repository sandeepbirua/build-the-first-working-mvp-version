class BusinessCapabilityAgent:
    def explain(self, jira: dict, scan: dict, schema: dict) -> dict:
        capabilities = []
        if jira.get("business_requirement"):
            capabilities.append(jira["business_requirement"])
        if scan.get("architecture_summary"):
            capabilities.append(scan["architecture_summary"])
        table_names = [table["name"] for table in schema.get("tables", [])]
        return {
            "plain_language_flow": " -> ".join(capabilities) or "Provide Jira, code scan, or schema context to generate a business flow.",
            "code_impact": scan.get("layers", {}),
            "database_impact": table_names,
            "questions": [
                "Which user role owns this workflow?",
                "What is the source of truth for the state transition?",
                "What audit or compliance events must be captured?",
            ],
        }
