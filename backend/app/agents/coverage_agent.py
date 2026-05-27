class CoverageAgent:
    def analyze(self, scan: dict) -> dict:
        layers = scan.get("layers", {})
        has_tests = bool(layers.get("Tests"))
        return {
            "coverage_available": False,
            "detected_test_files": layers.get("Tests", []),
            "risk": "medium" if has_tests else "high",
            "recommendations": [
                "Run native coverage tooling for the target stack.",
                "Prioritize coverage for services, controllers, repositories, and validation logic.",
                "Add regression tests for every approved patch.",
            ],
        }
