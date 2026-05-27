from fastapi import APIRouter

from app.agents.business_capability_agent import BusinessCapabilityAgent
from app.agents.code_impact_agent import CodeImpactAgent
from app.agents.coverage_agent import CoverageAgent
from app.agents.jira_comment_agent import JiraCommentAgent
from app.agents.testing_agent import TestingAgent
from app.schemas.common import AgentChatRequest, ApiResponse, ImpactRequest
from app.services.response_formatter import format_agent_response
from app.tools.test_runner import discover_test_command, run_project_tests

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/business-capability", response_model=ApiResponse)
def business_capability(payload: dict, debug: bool = False) -> ApiResponse:
    raw = BusinessCapabilityAgent().explain(payload.get("jira", {}), payload.get("scan", {}), payload.get("schema", {}))
    return ApiResponse(data=format_agent_response("business_capability_analyzer", raw, debug))


@router.post("/impact", response_model=ApiResponse)
def impact(request: ImpactRequest, debug: bool = False) -> ApiResponse:
    schema = (request.model_extra or {}).get("schema") or request.schema_payload
    raw = CodeImpactAgent().analyze(request.requirement, request.scan, schema)
    return ApiResponse(data=format_agent_response("code_impact_analyzer", raw, debug))


@router.post("/testing", response_model=ApiResponse)
def testing(payload: dict, debug: bool = False) -> ApiResponse:
    raw = TestingAgent().analyze(payload.get("requirement", ""), payload.get("impact", {}))
    project_path = payload.get("project_path") or payload.get("scan", {}).get("root", "")
    if project_path:
        raw["test_discovery"] = discover_test_command(project_path, payload.get("scan", {}))
    return ApiResponse(data=format_agent_response("testing_intelligence", raw, debug))


@router.post("/testing/run", response_model=ApiResponse)
def run_testing(payload: dict, debug: bool = False) -> ApiResponse:
    project_path = payload.get("project_path") or payload.get("scan", {}).get("root", "")
    execution = run_project_tests(project_path, payload.get("scan", {}), payload.get("approved", False))
    raw = TestingAgent().analyze(payload.get("requirement", ""), payload.get("impact", {}))
    raw["test_execution"] = execution
    raw["test_discovery"] = {
        key: execution.get(key)
        for key in ("has_tests", "reason", "command", "test_files")
    }
    return ApiResponse(data=format_agent_response("testing_intelligence", raw, debug))


@router.post("/coverage", response_model=ApiResponse)
def coverage(payload: dict, debug: bool = False) -> ApiResponse:
    raw = CoverageAgent().analyze(payload.get("scan", {}))
    return ApiResponse(data=format_agent_response("coverage_analyzer", raw, debug))


@router.post("/jira-comment", response_model=ApiResponse)
def jira_comment(payload: dict, debug: bool = False) -> ApiResponse:
    raw = JiraCommentAgent().draft(payload.get("jira", {}), payload.get("impact", {}), payload.get("schema", {}))
    return ApiResponse(data=format_agent_response("jira_comment_generator", raw, debug))


@router.post("/chat", response_model=ApiResponse)
def chat(request: AgentChatRequest) -> ApiResponse:
    message = request.message.lower()
    context = request.context or {}
    has_scan = bool(context.get("scan"))
    has_schema = bool(context.get("schema"))
    if any(word in message for word in ("implement", "improve", "change", "fix", "add", "code", "requirement")):
        if has_scan:
            answer = (
                "I can help create this as an approval-gated code proposal. Open Implement Requirement, paste the requirement, "
                "click Generate Code Proposal, review the diff, then approve only when you are satisfied. No code is written before approval."
            )
        else:
            answer = (
                "First scan the project in Project Scanner so I can detect the language, root folder, and architecture. "
                "After that, open Implement Requirement and I can generate a safe patch proposal for your requirement."
            )
    elif any(word in message for word in ("sql", "database", "db", "query", "connection")):
        answer = (
            "Use Database Explorer or SQL Assistant. Scan the project first, then click Read DB From Project to detect connection strings. "
            "For SQLite, DevPilot can read the local .db file directly. For SQL Server/PostgreSQL/MySQL, install the required Python driver and verify the server is reachable."
            if not has_schema
            else "A database schema is loaded. Ask your SQL question in SQL Assistant and DevPilot will generate a SELECT query with approval controls."
        )
    elif any(word in message for word in ("test", "coverage", "unit", "integration")):
        answer = (
            "Open Testing and click Discover or Generate Test Cases. If test files exist, DevPilot will suggest the test command. "
            "If no tests exist, it will generate practical unit, integration, API, edge-case, and negative test scenarios."
        )
    else:
        answer = (
            "Tell me whether you want to implement a requirement, analyze SQL/database, generate tests, or review a patch. "
            "I will route you to the approval-gated workflow and explain the next action."
        )
    return ApiResponse(
        data={
            "answer": answer,
            "context_keys": list(context.keys()),
        }
    )
