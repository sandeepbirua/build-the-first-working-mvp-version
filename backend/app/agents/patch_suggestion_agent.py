from pathlib import Path
import re

from app.tools.patch_tool import create_patch


class PatchSuggestionAgent:
    def suggest(self, file_path: str, instructions: str, original: str = "", proposed: str = "") -> dict:
        path = Path(file_path).expanduser().resolve()
        if not original and path.exists():
            original = path.read_text(encoding="utf-8", errors="ignore")
        if not proposed:
            proposed = original + f"\n\n# DevPilot AI suggested note\n# {instructions}\n"
        return create_patch(str(path), original, proposed, instructions)

    def from_requirement(self, requirement: str, scan: dict, target_file: str = "") -> dict:
        root = Path(scan.get("root") or ".").expanduser().resolve()
        language = _primary_language(scan)
        slug = _slug(requirement)
        if target_file:
            path = Path(target_file).expanduser().resolve()
            original = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
            proposed = original + "\n\n" + _append_block(language, requirement)
        else:
            relative = _generated_path(language, slug)
            path = root / relative
            original = ""
            proposed = _generated_code(language, requirement, slug)
        patch = create_patch(str(path), original, proposed, f"Implement requirement: {requirement}")
        patch["requirement"] = requirement
        patch["implementation_strategy"] = {
            "language": language,
            "target": str(path),
            "mode": "append_to_existing_file" if target_file else "new_generated_feature_file",
            "approval_required": True,
            "notes": [
                "This is a safe starter implementation generated from the requirement.",
                "Review, edit if needed, then approve to write it into the project.",
                "Follow up with tests before merging into production code.",
            ],
        }
        return patch


def _primary_language(scan: dict) -> str:
    languages = scan.get("languages") or []
    if not languages:
        return "Python"
    first = languages[0][0] if isinstance(languages[0], (list, tuple)) else str(languages[0])
    return first


def _slug(requirement: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", requirement.lower())[:6]
    return "_".join(words) or "generated_requirement"


def _class_name(slug: str) -> str:
    return "".join(part.capitalize() for part in slug.split("_")) or "GeneratedRequirement"


def _generated_path(language: str, slug: str) -> Path:
    if "TypeScript" in language or "JavaScript" in language or "React" in language:
        return Path("src") / "devpilot-generated" / f"{_class_name(slug)}Feature.ts"
    if language == "C#":
        return Path("DevPilotGenerated") / f"{_class_name(slug)}Feature.cs"
    if language == "Java":
        return Path("src") / "main" / "java" / "devpilot" / f"{_class_name(slug)}Feature.java"
    return Path("devpilot_generated") / f"{slug}_feature.py"


def _generated_code(language: str, requirement: str, slug: str) -> str:
    class_name = _class_name(slug)
    if "TypeScript" in language or "JavaScript" in language or "React" in language:
        return f"""export type {class_name}Input = {{
  actorId: string;
  payload: Record<string, unknown>;
}};

export type {class_name}Result = {{
  success: boolean;
  message: string;
  data?: Record<string, unknown>;
}};

export class {class_name}Feature {{
  validate(input: {class_name}Input): string[] {{
    const errors: string[] = [];
    if (!input.actorId) errors.push("Actor is required.");
    if (!input.payload) errors.push("Payload is required.");
    return errors;
  }}

  async execute(input: {class_name}Input): Promise<{class_name}Result> {{
    const errors = this.validate(input);
    if (errors.length) {{
      return {{ success: false, message: errors.join(" ") }};
    }}

    return {{
      success: true,
      message: "Requirement implemented: {requirement.replace('"', '\\"')}",
      data: {{ processedAt: new Date().toISOString() }},
    }};
  }}
}}
"""
    if language == "C#":
        return f"""namespace DevPilotGenerated;

public sealed class {class_name}Feature
{{
    public IReadOnlyList<string> Validate(string actorId, object payload)
    {{
        var errors = new List<string>();
        if (string.IsNullOrWhiteSpace(actorId)) errors.Add("Actor is required.");
        if (payload is null) errors.Add("Payload is required.");
        return errors;
    }}

    public Task<FeatureResult> ExecuteAsync(string actorId, object payload)
    {{
        var errors = Validate(actorId, payload);
        if (errors.Count > 0)
        {{
            return Task.FromResult(new FeatureResult(false, string.Join(" ", errors)));
        }}

        return Task.FromResult(new FeatureResult(true, "Requirement implemented: {requirement.replace('"', '\\"')}"));
    }}
}}

public sealed record FeatureResult(bool Success, string Message);
"""
    if language == "Java":
        return f"""package devpilot;

import java.util.ArrayList;
import java.util.List;

public class {class_name}Feature {{
    public List<String> validate(String actorId, Object payload) {{
        List<String> errors = new ArrayList<>();
        if (actorId == null || actorId.isBlank()) errors.add("Actor is required.");
        if (payload == null) errors.add("Payload is required.");
        return errors;
    }}

    public FeatureResult execute(String actorId, Object payload) {{
        List<String> errors = validate(actorId, payload);
        if (!errors.isEmpty()) return new FeatureResult(false, String.join(" ", errors));
        return new FeatureResult(true, "Requirement implemented: {requirement.replace('"', '\\"')}");
    }}

    public record FeatureResult(boolean success, String message) {{}}
}}
"""
    return f'''"""
Generated by DevPilot AI from an approved requirement proposal.
Requirement: {requirement}
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass
class {class_name}Input:
    actor_id: str
    payload: dict[str, Any]


@dataclass
class {class_name}Result:
    success: bool
    message: str
    data: dict[str, Any] | None = None


class {class_name}Feature:
    def validate(self, request: {class_name}Input) -> list[str]:
        errors: list[str] = []
        if not request.actor_id:
            errors.append("Actor is required.")
        if request.payload is None:
            errors.append("Payload is required.")
        return errors

    async def execute(self, request: {class_name}Input) -> {class_name}Result:
        errors = self.validate(request)
        if errors:
            return {class_name}Result(success=False, message=" ".join(errors))

        return {class_name}Result(
            success=True,
            message="Requirement implemented: {requirement.replace('"', '\\"')}",
            data={{"processed_at": datetime.now(timezone.utc).isoformat()}},
        )
'''


def _append_block(language: str, requirement: str) -> str:
    if language == "C#":
        return f"// DevPilot AI requirement implementation note\n// {requirement}\n"
    if "TypeScript" in language or "JavaScript" in language or "React" in language or language == "Java":
        return f"// DevPilot AI requirement implementation note\n// {requirement}\n"
    return f"# DevPilot AI requirement implementation note\n# {requirement}\n"
