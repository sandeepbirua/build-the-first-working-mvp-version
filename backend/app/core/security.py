from pathlib import Path
from typing import Any

SECRET_KEYS = ("password", "secret", "token", "apikey", "api_key", "connection_string")


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: "***REDACTED***" if any(secret in key.lower() for secret in SECRET_KEYS) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def ensure_within_root(path: str | Path, root: str | Path) -> Path:
    resolved_path = Path(path).expanduser().resolve()
    resolved_root = Path(root).expanduser().resolve()
    if resolved_path != resolved_root and resolved_root not in resolved_path.parents:
        raise ValueError(f"Path is outside allowed root: {resolved_path}")
    return resolved_path
