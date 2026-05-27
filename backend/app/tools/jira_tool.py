def jira_api_status(configured: bool) -> dict:
    return {"configured": configured, "posting_requires_approval": True}
