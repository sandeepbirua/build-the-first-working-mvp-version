from app.tools.query_analyzer import classify_sql, explain_sql, generate_select, optimize_sql


class SqlAssistantAgent:
    def handle(self, question: str, sql: str, schema: dict, mode: str, approved: bool) -> dict:
        if mode == "generate":
            generated = generate_select(question, schema)
            return {"sql": generated, "analysis": classify_sql(generated), "approval_required": True}
        if mode == "explain":
            return {"sql": sql, "explanation": explain_sql(sql), "analysis": classify_sql(sql)}
        if mode == "optimize":
            return {"sql": sql, "suggestions": optimize_sql(sql), "analysis": classify_sql(sql)}
        classification = classify_sql(sql)
        if not approved:
            return {"blocked": True, "reason": "SQL execution requires human approval.", "analysis": classification}
        if classification["is_destructive"]:
            return {"blocked": True, "reason": "Destructive SQL requires explicit out-of-band confirmation in this MVP.", "analysis": classification}
        return {"approved": True, "message": "Execution adapter is stubbed in MVP. Query is classified safe for SELECT execution.", "analysis": classification}
