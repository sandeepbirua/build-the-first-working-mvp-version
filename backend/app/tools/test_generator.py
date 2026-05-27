def generate_test_plan(requirement: str, impact: dict | None = None) -> dict:
    modules = [item.get("file") or item.get("module") for item in (impact or {}).get("impacted_files", [])][:8]
    return {
        "unit_tests": [
            "Validate happy path business rules using Arrange/Act/Assert.",
            "Validate null, empty, and malformed inputs.",
            "Mock repository, clock, logger, and external API dependencies.",
            "Assert domain errors and exception paths explicitly.",
        ],
        "integration_tests": [
            "Exercise API endpoint with realistic request/response payloads.",
            "Verify database persistence with setup and teardown isolation.",
            "Check authorization and validation failures.",
        ],
        "api_tests": [
            "Generate Postman collection for primary workflow.",
            "Validate OpenAPI contract status codes and response schema.",
        ],
        "coverage_matrix": [
            {"area": "Positive scenario", "priority": "P0", "status": "recommended"},
            {"area": "Negative scenario", "priority": "P0", "status": "recommended"},
            {"area": "Boundary values", "priority": "P1", "status": "recommended"},
            {"area": "Security validation", "priority": "P1", "status": "recommended"},
            {"area": "Regression impacted modules", "priority": "P1", "status": "recommended"},
        ],
        "impacted_test_targets": modules,
        "sample_pytest": "def test_business_rule_happy_path(service, repository):\n    # arrange\n    repository.load.return_value = {'status': 'active'}\n\n    # act\n    result = service.execute('valid-id')\n\n    # assert\n    assert result.status == 'success'\n    repository.save.assert_called_once()",
        "sample_xunit": "[Fact]\npublic async Task Execute_WhenInputIsValid_ReturnsSuccess()\n{\n    // Arrange\n    var repository = new Mock<IRepository>();\n\n    // Act\n    var result = await service.ExecuteAsync(request);\n\n    // Assert\n    result.Status.Should().Be(\"Success\");\n}",
    }
