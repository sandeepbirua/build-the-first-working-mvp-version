from app.tools.schema_reader import read_schema


class DatabaseIntelligenceAgent:
    def read(self, payload: dict) -> dict:
        schema = read_schema(payload)
        schema["summary"] = self.summarize(schema)
        return schema

    def summarize(self, schema: dict) -> str:
        tables = schema.get("tables", [])
        return f"Detected {len(tables)} tables, {len(schema.get('views', []))} views, {len(schema.get('procedures', []))} procedures, and {len(schema.get('triggers', []))} triggers."

    def from_project(self, scan: dict) -> dict:
        connections = scan.get("connection_strings", [])
        usable = [item for item in connections if item.get("dialect") == "sqlite" and item.get("sqlite_path")]
        if usable:
            schema = read_schema({"dialect": "sqlite", "sqlite_path": usable[0]["sqlite_path"]})
            schema["connection_source"] = usable[0]
            schema["detected_connections"] = connections
            schema["summary"] = self.summarize(schema)
            return schema
        return {
            "dialect": "project",
            "tables": [],
            "views": [],
            "procedures": [],
            "triggers": [],
            "detected_connections": connections,
            "summary": "No usable local SQLite database file was found from project connection strings. Server database connectors require configured drivers and credentials.",
            "next_action": "Confirm the connection string, database type, and driver. For SQLite, ensure the .db/.sqlite file path exists locally.",
        }
