from app.agents.code_architecture_agent import CodeArchitectureAgent
from app.agents.refactoring_agent import RefactoringAgent
from app.services.project_context_store import save_project_context
from app.services.report_generator import ReportGenerator
from app.services.scan_store import save_scan


class ProjectScannerService:
    def scan(self, project_path: str) -> dict:
        scan = CodeArchitectureAgent().analyze(project_path)
        scan["refactoring"] = RefactoringAgent().suggest(scan)
        scan = save_project_context(scan)
        save_scan(scan)
        report = ReportGenerator().as_payload(scan)
        return {
            "projectId": scan["project_id"],
            "project_id": scan["project_id"],
            "report": report["markdown"],
            "html": report["html"],
            "summary": {
                "root": scan.get("root"),
                "file_count": scan.get("file_count", 0),
                "languages": scan.get("languages", []),
                "frameworks": scan.get("frameworks", []),
                "entry_points": scan.get("entry_points", []),
            },
            "downloadLinks": {
                "markdown": f"/api/projects/{scan['project_id']}/scan-report?format=markdown",
                "html": f"/api/projects/{scan['project_id']}/scan-report?format=html",
                "docx": f"/api/projects/{scan['project_id']}/scan-report?format=docx",
            },
            "scan": scan,
        }
