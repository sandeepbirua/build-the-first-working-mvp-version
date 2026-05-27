from app.tools.test_generator import generate_test_plan


class TestingAgent:
    def analyze(self, requirement: str, impact: dict | None = None) -> dict:
        return generate_test_plan(requirement, impact)
