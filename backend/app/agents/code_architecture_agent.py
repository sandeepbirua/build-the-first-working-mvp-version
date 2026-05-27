from app.tools.file_scanner import scan_project


class CodeArchitectureAgent:
    def analyze(self, path: str) -> dict:
        return scan_project(path)
