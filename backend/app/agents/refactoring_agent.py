class RefactoringAgent:
    def suggest(self, scan: dict) -> dict:
        suggestions = [
            "Isolate business logic in services and keep controllers thin.",
            "Use dependency injection for repositories, clocks, gateways, and loggers.",
            "Prefer async database/API operations where framework support exists.",
            "Add structured logging with correlation IDs around workflow boundaries.",
            "Move validation into explicit validators or domain methods.",
            "Add tests around edge cases before larger refactors.",
        ]
        if not scan.get("layers", {}).get("Tests"):
            suggestions.insert(0, "Testing layer is not clearly detected; add focused unit and integration tests.")
        return {"suggestions": suggestions, "risk": "low", "notes": "These are advisory and require patch approval before file changes."}
