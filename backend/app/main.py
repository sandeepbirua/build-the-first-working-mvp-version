from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import agent_routes, database_routes, jira_routes, patch_routes, project_routes, realtime_routes, report_routes
from app.core.config import get_settings
from app.core.logging import configure_logging

configure_logging()

settings = get_settings()
app = FastAPI(
    title="DevPilot AI",
    description="Enterprise AI Developer Copilot with human-controlled approval workflow.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1):\d+$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(project_routes.router, prefix="/api")
app.include_router(project_routes.projects_router, prefix="/api")
app.include_router(report_routes.router, prefix="/api")
app.include_router(realtime_routes.router, prefix="/api")
app.include_router(jira_routes.router, prefix="/api")
app.include_router(database_routes.router, prefix="/api")
app.include_router(agent_routes.router, prefix="/api")
app.include_router(patch_routes.router, prefix="/api")


@app.get("/api/health")
def health() -> dict:
    return {
        "name": "DevPilot AI",
        "status": "ok",
        "env": settings.env,
        "llm_provider": settings.llm_provider,
        "approval_workflow": "required_for_patches_and_sql",
    }
