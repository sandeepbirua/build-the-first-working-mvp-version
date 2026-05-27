from fastapi import APIRouter

from app.agents.jira_story_agent import JiraStoryAgent
from app.schemas.common import ApiResponse, JiraAnalyzeRequest
from app.services.response_formatter import format_agent_response

router = APIRouter(prefix="/jira", tags=["jira"])


@router.post("/analyze", response_model=ApiResponse)
def analyze_story(request: JiraAnalyzeRequest, debug: bool = False) -> ApiResponse:
    raw = JiraStoryAgent().analyze(request.story)
    return ApiResponse(data=format_agent_response("jira_story_analyzer", raw, debug))
