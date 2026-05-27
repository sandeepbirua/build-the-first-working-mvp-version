from fastapi import APIRouter, HTTPException

from app.agents.database_intelligence_agent import DatabaseIntelligenceAgent
from app.agents.sql_assistant_agent import SqlAssistantAgent
from app.schemas.common import ApiResponse, SchemaReadRequest, SqlAssistRequest
from app.services.response_formatter import format_agent_response

router = APIRouter(prefix="/database", tags=["database"])


@router.post("/schema", response_model=ApiResponse)
def read_schema(request: SchemaReadRequest, debug: bool = False) -> ApiResponse:
    try:
        raw = DatabaseIntelligenceAgent().read(request.model_dump())
        return ApiResponse(data=format_agent_response("database_analyzer", raw, debug))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/from-project", response_model=ApiResponse)
def read_schema_from_project(payload: dict, debug: bool = False) -> ApiResponse:
    try:
        raw = DatabaseIntelligenceAgent().from_project(payload.get("scan", {}))
        return ApiResponse(data=format_agent_response("database_analyzer", raw, debug))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/sql", response_model=ApiResponse)
def sql_assistant(request: SqlAssistRequest, debug: bool = False) -> ApiResponse:
    schema = (request.model_extra or {}).get("schema") or request.schema_payload
    raw = SqlAssistantAgent().handle(request.question, request.sql, schema, request.mode, request.approved)
    return ApiResponse(data=format_agent_response("sql_assistant", raw, debug))
