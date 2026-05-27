import uuid
from datetime import datetime, timezone

SCAN_STORE: dict[str, dict] = {}


def save_scan(scan: dict) -> dict:
    project_id = scan.get("project_id") or str(uuid.uuid4())
    scan["project_id"] = project_id
    scan["scanned_at"] = datetime.now(timezone.utc).isoformat()
    SCAN_STORE[project_id] = scan
    return scan


def get_scan(project_id: str) -> dict:
    if project_id not in SCAN_STORE:
        raise KeyError(f"Project scan not found: {project_id}")
    return SCAN_STORE[project_id]
