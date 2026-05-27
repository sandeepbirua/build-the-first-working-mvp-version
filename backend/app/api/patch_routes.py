from fastapi import APIRouter, HTTPException

from app.agents.human_approval_agent import HumanApprovalAgent
from app.agents.patch_suggestion_agent import PatchSuggestionAgent
from app.schemas.common import ApiResponse, PatchDecisionRequest, PatchRequest, RequirementPatchRequest
from app.services.response_formatter import format_agent_response

router = APIRouter(prefix="/patches", tags=["patches"])


@router.post("/suggest", response_model=ApiResponse)
def suggest_patch(request: PatchRequest, debug: bool = False) -> ApiResponse:
    try:
        raw = PatchSuggestionAgent().suggest(request.file_path, request.instructions, request.original, request.proposed)
        return ApiResponse(data=format_agent_response("patch_review", raw, debug))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/from-requirement", response_model=ApiResponse)
def suggest_patch_from_requirement(request: RequirementPatchRequest, debug: bool = False) -> ApiResponse:
    try:
        raw = PatchSuggestionAgent().from_requirement(request.requirement, request.scan, request.target_file)
        return ApiResponse(data=format_agent_response("patch_review", raw, debug))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/decision", response_model=ApiResponse)
def decide_patch(request: PatchDecisionRequest, debug: bool = False) -> ApiResponse:
    try:
        raw = HumanApprovalAgent().decide(request.patch_id, request.decision, request.edited_content)
        return ApiResponse(data=format_agent_response("patch_review", raw, debug))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=ApiResponse)
def list_patches() -> ApiResponse:
    return ApiResponse(data=HumanApprovalAgent().history())
