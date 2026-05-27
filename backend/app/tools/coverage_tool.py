def coverage_command_for(language: str) -> str:
    return {
        "Python": "pytest --cov",
        "C#": "dotnet test /p:CollectCoverage=true",
        "Java": "mvn test jacoco:report",
        "JavaScript": "npm test -- --coverage",
        "TypeScript": "npm test -- --coverage",
    }.get(language, "Use the native coverage tool for this stack.")
