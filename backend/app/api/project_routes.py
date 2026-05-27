from fastapi import APIRouter, HTTPException, Response

from app.agents.code_architecture_agent import CodeArchitectureAgent
from app.agents.refactoring_agent import RefactoringAgent
from app.schemas.common import ApiResponse, ProjectScanRequest
from app.services.report_generator import ReportGenerator
from app.services.scan_store import get_scan, save_scan

router = APIRouter(prefix="/project", tags=["project"])
projects_router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/scan", response_model=ApiResponse)
def scan_project(request: ProjectScanRequest, debug: bool = False) -> ApiResponse:
    try:
        scan = CodeArchitectureAgent().analyze(request.path)
        scan["refactoring"] = RefactoringAgent().suggest(scan)
        scan = save_scan(scan)
        report = ReportGenerator().as_payload(scan)
        if debug:
            scan["report"] = report
            return ApiResponse(data=scan)
        return ApiResponse(
            data={
                "format": "document",
                "contentType": "markdown",
                "content": report["markdown"],
                "html": report["html"],
                "project_id": scan["project_id"],
                "downloadLinks": {
                    "markdown": f"/api/projects/{scan['project_id']}/scan-report?format=markdown",
                    "html": f"/api/projects/{scan['project_id']}/scan-report?format=html",
                    "docx": f"/api/projects/{scan['project_id']}/scan-report?format=docx",
                },
            }
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@projects_router.get("/{project_id}/scan-report")
def scan_report(project_id: str, format: str = "markdown") -> Response:
    try:
        scan = get_scan(project_id)
        content, media_type, filename = ReportGenerator().generate(scan, format)
        headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
        return Response(content=content, media_type=media_type, headers=headers)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
