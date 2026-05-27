from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ApiResponse(BaseModel):
    ok: bool = True
    data: Any = None
    message: str = ""


class ProjectScanRequest(BaseModel):
    path: str


class JiraAnalyzeRequest(BaseModel):
    story: str


class SchemaReadRequest(BaseModel):
    dialect: str = "ddl"
    ddl: str = ""
    sqlite_path: str = ""
    connection_string: str = ""
    project_root: str = ""
    connection: dict[str, Any] = Field(default_factory=dict)


class SqlAssistRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    question: str = ""
    sql: str = ""
    schema_payload: dict[str, Any] = Field(default_factory=dict)
    mode: Literal["generate", "explain", "optimize", "execute"] = "generate"
    approved: bool = False


class ImpactRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    requirement: str
    scan: dict[str, Any] = Field(default_factory=dict)
    schema_payload: dict[str, Any] = Field(default_factory=dict)


class PatchRequest(BaseModel):
    file_path: str
    instructions: str
    original: str = ""
    proposed: str = ""


class RequirementPatchRequest(BaseModel):
    requirement: str
    scan: dict[str, Any] = Field(default_factory=dict)
    target_file: str = ""


class PatchDecisionRequest(BaseModel):
    patch_id: str
    decision: Literal["approved", "rejected", "edited"]
    edited_content: str = ""


class AgentChatRequest(BaseModel):
    message: str
    context: dict[str, Any] = Field(default_factory=dict)
