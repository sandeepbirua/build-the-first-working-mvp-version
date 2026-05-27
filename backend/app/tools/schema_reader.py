from __future__ import annotations

import re
import sqlite3
from pathlib import Path


def read_schema(payload: dict) -> dict:
    dialect = payload.get("dialect", "ddl").lower()
    connection_string = payload.get("connection_string") or (payload.get("connection") or {}).get("connection_string") or ""
    if connection_string:
        parsed = parse_connection_string(connection_string, Path(payload.get("project_root") or ".").expanduser().resolve())
        if parsed["dialect"] == "sqlite" and parsed.get("sqlite_path"):
            schema = read_sqlite_schema(parsed["sqlite_path"])
            schema["connection_status"] = "connected"
            schema["connection"] = {key: value for key, value in parsed.items() if key != "raw"}
            return schema
        return read_server_schema(parsed)
    if dialect == "sqlite" and payload.get("sqlite_path"):
        return read_sqlite_schema(payload["sqlite_path"])
    if payload.get("ddl"):
        return parse_ddl(payload["ddl"], dialect=dialect)
    connection = payload.get("connection") or {}
    return {
        "dialect": dialect,
        "tables": [],
        "views": [],
        "procedures": [],
        "connection_status": "validated_config_only",
        "note": f"{dialect} driver execution is intentionally stubbed in the MVP; metadata adapters are isolated behind tools/*_tool.py.",
        "configured_host": connection.get("host") or connection.get("server") or "",
        "database": connection.get("database") or "",
    }


def parse_connection_string(connection_string: str, project_root: Path | None = None) -> dict:
    raw = connection_string.strip().strip('"').strip("'")
    lowered = raw.lower()
    parts = {}
    for item in raw.split(";"):
        if "=" in item:
            key, value = item.split("=", 1)
            parts[key.strip().lower()] = value.strip()
    dialect = "unknown"
    sqlite_path = ""
    data_source = parts.get("data source", "")
    if "sqlite" in lowered or ".db" in lowered or ".sqlite" in lowered or data_source.lower().endswith((".db", ".sqlite", ".sqlite3")):
        dialect = "sqlite"
        source = raw.replace("sqlite:///", "")
        if data_source:
            source = data_source
        candidate = Path(source)
        if not candidate.is_absolute() and project_root:
            candidate = project_root / candidate
        sqlite_path = str(candidate.resolve()) if candidate.exists() else ""
    elif "port=5432" in lowered or "postgres" in lowered:
        dialect = "postgresql"
    elif "mysql" in lowered or "port=3306" in lowered:
        dialect = "mysql"
    elif "server" in parts or "data source" in parts:
        dialect = "sqlserver"
    return {
        "raw": raw,
        "dialect": dialect,
        "sqlite_path": sqlite_path,
        "host": parts.get("host") or parts.get("server") or parts.get("data source") or "",
        "database": parts.get("database") or parts.get("initial catalog") or "",
        "user": parts.get("user id") or parts.get("uid") or parts.get("user") or "",
        "password_present": bool(parts.get("password") or parts.get("pwd")),
    }


def read_server_schema(parsed: dict) -> dict:
    dialect = parsed.get("dialect", "unknown")
    try:
        if dialect == "postgresql":
            return _read_postgres_schema(parsed)
        if dialect == "mysql":
            return _read_mysql_schema(parsed)
        if dialect == "sqlserver":
            return _read_sqlserver_schema(parsed)
    except ImportError as exc:
        return _driver_missing(dialect, str(exc), parsed)
    except Exception as exc:
        return {
            "dialect": dialect,
            "tables": [],
            "views": [],
            "procedures": [],
            "triggers": [],
            "connection_status": "failed",
            "error": str(exc),
            "next_action": "Verify server accessibility, credentials, firewall/VPN, and driver installation.",
        }
    return {
        "dialect": dialect,
        "tables": [],
        "views": [],
        "procedures": [],
        "triggers": [],
        "connection_status": "unsupported",
        "next_action": "Provide a SQLite file or install/configure the server database driver.",
    }


def _driver_missing(dialect: str, error: str, parsed: dict) -> dict:
    install = {
        "postgresql": "pip install psycopg[binary]",
        "mysql": "pip install mysql-connector-python",
        "sqlserver": "pip install pyodbc and install Microsoft ODBC Driver for SQL Server",
    }.get(dialect, "Install the database driver for this dialect.")
    return {
        "dialect": dialect,
        "tables": [],
        "views": [],
        "procedures": [],
        "triggers": [],
        "connection_status": "driver_missing",
        "configured_host": parsed.get("host", ""),
        "database": parsed.get("database", ""),
        "error": error,
        "next_action": install,
    }


def _read_postgres_schema(parsed: dict) -> dict:
    import psycopg

    with psycopg.connect(parsed["raw"]) as conn:
        rows = conn.execute("select table_name from information_schema.tables where table_schema='public' order by table_name").fetchall()
        tables = [{"name": row[0], "columns": [], "primary_keys": [], "foreign_keys": [], "indexes": []} for row in rows]
    return {"dialect": "postgresql", "tables": tables, "views": [], "procedures": [], "triggers": [], "connection_status": "connected"}


def _read_mysql_schema(parsed: dict) -> dict:
    import mysql.connector

    conn = mysql.connector.connect(host=parsed.get("host"), database=parsed.get("database"), user=parsed.get("user"))
    cursor = conn.cursor()
    cursor.execute("select table_name from information_schema.tables where table_schema = database() order by table_name")
    tables = [{"name": row[0], "columns": [], "primary_keys": [], "foreign_keys": [], "indexes": []} for row in cursor.fetchall()]
    conn.close()
    return {"dialect": "mysql", "tables": tables, "views": [], "procedures": [], "triggers": [], "connection_status": "connected"}


def _read_sqlserver_schema(parsed: dict) -> dict:
    import pyodbc

    conn = pyodbc.connect(parsed["raw"], timeout=10)
    cursor = conn.cursor()
    cursor.execute("select table_name from information_schema.tables where table_type='BASE TABLE' order by table_name")
    tables = [{"name": row[0], "columns": [], "primary_keys": [], "foreign_keys": [], "indexes": []} for row in cursor.fetchall()]
    conn.close()
    return {"dialect": "sqlserver", "tables": tables, "views": [], "procedures": [], "triggers": [], "connection_status": "connected"}


def parse_ddl(ddl: str, dialect: str = "ddl") -> dict:
    tables = []
    for match in re.finditer(r"create\s+table\s+([\w\.\[\]\"`]+)\s*\((.*?)\);", ddl, flags=re.I | re.S):
        name = _clean_identifier(match.group(1))
        body = match.group(2)
        columns = []
        primary_keys = []
        foreign_keys = []
        for raw_line in body.splitlines():
            line = raw_line.strip().rstrip(",")
            if not line:
                continue
            lowered = line.lower()
            if lowered.startswith("primary key"):
                primary_keys.extend(re.findall(r"[\w]+", line[line.find("(") :]))
                continue
            if lowered.startswith("foreign key"):
                foreign_keys.append(line)
                continue
            parts = line.split()
            column_name = _clean_identifier(parts[0])
            column_type = parts[1] if len(parts) > 1 else "unknown"
            columns.append(
                {
                    "name": column_name,
                    "type": column_type,
                    "nullable": "not null" not in lowered,
                    "primary_key": "primary key" in lowered,
                    "foreign_key": "references" in lowered,
                }
            )
            if "primary key" in lowered:
                primary_keys.append(column_name)
            if "references" in lowered:
                foreign_keys.append(line)
        tables.append({"name": name, "columns": columns, "primary_keys": primary_keys, "foreign_keys": foreign_keys, "indexes": []})
    views = [_clean_identifier(item) for item in re.findall(r"create\s+view\s+([\w\.\[\]\"`]+)", ddl, flags=re.I)]
    procedures = [_clean_identifier(item) for item in re.findall(r"create\s+(?:procedure|proc)\s+([\w\.\[\]\"`]+)", ddl, flags=re.I)]
    triggers = [_clean_identifier(item) for item in re.findall(r"create\s+trigger\s+([\w\.\[\]\"`]+)", ddl, flags=re.I)]
    return {"dialect": dialect, "tables": tables, "views": views, "procedures": procedures, "triggers": triggers}


def read_sqlite_schema(sqlite_path: str) -> dict:
    path = Path(sqlite_path).expanduser().resolve()
    if not path.exists():
        raise ValueError(f"SQLite database not found: {path}")
    tables = []
    with sqlite3.connect(path) as conn:
        for (table_name,) in conn.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name"):
            columns = [
                {
                    "name": row[1],
                    "type": row[2],
                    "nullable": not bool(row[3]),
                    "primary_key": bool(row[5]),
                    "foreign_key": False,
                }
                for row in conn.execute(f"pragma table_info('{table_name}')")
            ]
            foreign_keys = [str(row) for row in conn.execute(f"pragma foreign_key_list('{table_name}')")]
            indexes = [row[1] for row in conn.execute(f"pragma index_list('{table_name}')")]
            tables.append({"name": table_name, "columns": columns, "primary_keys": [c["name"] for c in columns if c["primary_key"]], "foreign_keys": foreign_keys, "indexes": indexes})
        views = [row[0] for row in conn.execute("select name from sqlite_master where type='view' order by name")]
        triggers = [row[0] for row in conn.execute("select name from sqlite_master where type='trigger' order by name")]
    return {"dialect": "sqlite", "path": str(path), "tables": tables, "views": views, "procedures": [], "triggers": triggers}


def _clean_identifier(value: str) -> str:
    return value.strip().strip("[]`\"")
