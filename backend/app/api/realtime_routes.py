from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.schemas.common import ApiResponse
from app.services.chat_orchestrator_service import ChatOrchestratorService
from app.services.code_patch_service import CodePatchService
from app.services.patch_apply_service import PatchApplyService
from app.services.project_context_store import get_project_context
from app.services.project_scanner_service import ProjectScannerService
from app.services.requirement_analysis_service import RequirementAnalysisService

router = APIRouter(tags=["realtime-workflow"])


class ProjectScanBody(BaseModel):
    projectPath: str


class ChatBody(BaseModel):
    projectId: str
    message: str


class RequirementAnalyzeBody(BaseModel):
    projectId: str
    requirement: str
    targetFile: str = ""


class RequirementPatchBody(BaseModel):
    projectId: str
    requirement: str
    targetFile: str = ""


@router.post("/projects/scan", response_model=ApiResponse)
def scan_project(body: ProjectScanBody) -> ApiResponse:
    try:
        return ApiResponse(data=ProjectScannerService().scan(body.projectPath))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/chat/message", response_model=ApiResponse)
def chat_message(body: ChatBody) -> ApiResponse:
    try:
        return ApiResponse(data=ChatOrchestratorService().handle(body.projectId, body.message))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/requirements/analyze", response_model=ApiResponse)
def analyze_requirement(body: RequirementAnalyzeBody) -> ApiResponse:
    try:
        scan = get_project_context(body.projectId)
        return ApiResponse(data=RequirementAnalysisService().analyze(scan, body.requirement, body.targetFile))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/requirements/generate-patch", response_model=ApiResponse)
def generate_patch(body: RequirementPatchBody) -> ApiResponse:
    try:
        scan = get_project_context(body.projectId)
        patch = CodePatchService().generate_patch(scan, body.requirement, body.targetFile)
        return ApiResponse(data=patch)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/patches/{patch_id}/approve", response_model=ApiResponse)
def approve_patch(patch_id: str, body: dict | None = None) -> ApiResponse:
    try:
        return ApiResponse(data=PatchApplyService().approve(patch_id, (body or {}).get("projectRoot", "")))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/patches/{patch_id}/reject", response_model=ApiResponse)
def reject_patch(patch_id: str) -> ApiResponse:
    try:
        return ApiResponse(data=PatchApplyService().reject(patch_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/patches/{patch_id}", response_model=ApiResponse)
def get_patch(patch_id: str) -> ApiResponse:
    try:
        return ApiResponse(data=PatchApplyService().get(patch_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
