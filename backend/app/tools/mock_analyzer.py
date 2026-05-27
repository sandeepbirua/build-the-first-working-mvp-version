def suggest_mocks(dependencies: list[str]) -> list[str]:
    return [f"Mock {dependency} at the service boundary." for dependency in dependencies]
