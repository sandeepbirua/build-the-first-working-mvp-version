def validate_connection_config(config: dict) -> dict:
    return {
        "valid_shape": bool(config.get("database") or config.get("sqlite_path")),
        "message": "Connection details accepted for metadata adapter. Secrets are never logged.",
    }
