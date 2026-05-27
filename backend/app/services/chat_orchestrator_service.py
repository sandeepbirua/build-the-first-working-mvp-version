from __future__ import annotations

from app.services.file_search_service import FileSearchService
from app.services.project_context_store import add_chat_message, get_chat_history, get_project_context


class ChatOrchestratorService:
    def handle(self, project_id: str, message: str) -> dict:
        scan = get_project_context(project_id)
        add_chat_message(project_id, "user", message)
        lowered = message.lower()
        referenced = FileSearchService().search(scan, message, limit=6)
        if "access" in lowered and "project" in lowered:
            answer = f"Yes. I can access the scanned project `{scan.get('root')}`. I found {scan.get('file_count', 0)} files, languages {scan.get('languages', [])[:3]}, and frameworks {', '.join(scan.get('frameworks', [])) or 'not clearly detected'}."
            actions = ["Ask about a file", "Analyze a requirement", "Generate a patch proposal"]
        elif any(term in lowered for term in ("where", "file", "login", "auth", "component", "page")):
            if referenced:
                top = referenced[0]
                answer = f"The best match is `{top['relativePath']}` with confidence {top['confidence']}. Reason: {top['reason']}."
            else:
                answer = "I could not find a confident file match. Try a more specific term or scan the correct project folder."
            actions = ["Analyze Requirement", "Generate Patch"]
        elif any(term in lowered for term in ("make", "improve", "change", "fix", "add", "implement")):
            answer = "This sounds like a code change request. I found candidate files below. Open Implement Requirement, confirm the target file, then generate a patch for approval."
            actions = ["Analyze Requirement", "Generate Patch", "Open Implement Requirement"]
        else:
            answer = "I searched the scanned project context and listed the most relevant files below. Ask for a specific workflow or requirement to continue."
            actions = ["Analyze Requirement", "Run Tests", "Open SQL Assistant"]
        add_chat_message(project_id, "assistant", answer)
        return {
            "answer": answer,
            "referencedFiles": referenced,
            "nextActions": actions,
            "history": get_chat_history(project_id)[-10:],
        }
