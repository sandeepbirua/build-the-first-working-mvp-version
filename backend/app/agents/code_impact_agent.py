import re


class CodeImpactAgent:
    def analyze(self, requirement: str, scan: dict, schema: dict) -> dict:
        terms = {term.lower() for term in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", requirement)}
        impacted = []
        for layer, files in scan.get("layers", {}).items():
            for file in files:
                score = sum(1 for term in terms if term in file.lower())
                if score or layer.lower() in requirement.lower():
                    impacted.append({"file": file, "layer": layer, "confidence": min(0.95, 0.45 + score * 0.15), "reason": f"Matched requirement terms or {layer} layer."})
        tables = []
        for table in schema.get("tables", []):
            if table["name"].lower() in requirement.lower() or any(term in table["name"].lower() for term in terms):
                tables.append({"table": table["name"], "confidence": 0.75, "reason": "Requirement term matched table name."})
        return {
            "impacted_files": impacted[:25],
            "impacted_tables": tables,
            "confidence": 0.7 if impacted or tables else 0.35,
            "reason": "Heuristic match across architecture layers, filenames, and schema names.",
        }
