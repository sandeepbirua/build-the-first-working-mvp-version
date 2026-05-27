import { Check, FileDiff, X } from "lucide-react";
import { ReportViewer } from "../components/ReportViewer";
import { Card, Field } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function PatchReview({ state, setState }: PageProps) {
  const target = state.patchFile ?? "";
  const instructions = state.patchInstructions ?? "Add a short DevPilot implementation note.";
  const proposed = state.patchProposed ?? "";
  const requirement = state.requirementToImplement ?? state.story ?? "";

  const suggest = useAsyncAction(async () => {
    const result = await api("/api/patches/suggest?debug=true", { file_path: target, instructions, proposed });
    const patches = await api("/api/patches");
    setState((current) => ({ ...current, activePatch: result.data.raw, patchReport: result.data, patches: patches.data }));
  });

  const implementRequirement = useAsyncAction(async () => {
    const result = await api("/api/patches/from-requirement?debug=true", {
      requirement,
      scan: state.scan ?? {},
      target_file: target,
    });
    const patches = await api("/api/patches");
    setState((current) => ({ ...current, activePatch: result.data.raw, patchReport: result.data, patches: patches.data }));
  });

  const decide = useAsyncAction(async (decision: "approved" | "rejected" | "edited") => {
    if (!state.activePatch?.id) return;
    const result = await api("/api/patches/decision?debug=true", { patch_id: state.activePatch.id, decision, edited_content: proposed });
    const patches = await api("/api/patches");
    setState((current) => ({ ...current, activePatch: result.data.raw, patchReport: result.data, patches: patches.data }));
  });

  return (
    <div className="grid two">
      <Card title="Patch Suggestion Agent">
        <Field label="Requirement to implement" rows={5} value={requirement} onChange={(value) => setState((current) => ({ ...current, requirementToImplement: value }))} />
        <button className="primary" onClick={() => implementRequirement.run()} disabled={!requirement || !state.scan}>
          <FileDiff size={17} /> Generate Code From Requirement
        </button>
        {!state.scan && <p className="muted">Run Project Scanner first so DevPilot can choose language and project location.</p>}
        <Field label="Target file path" rows={2} value={target} onChange={(value) => setState((current) => ({ ...current, patchFile: value }))} />
        <Field label="Instructions" rows={3} value={instructions} onChange={(value) => setState((current) => ({ ...current, patchInstructions: value }))} />
        <Field label="Optional edited/proposed content" rows={8} value={proposed} onChange={(value) => setState((current) => ({ ...current, patchProposed: value }))} />
        <button className="primary" onClick={() => suggest.run()} disabled={!target}><FileDiff size={17} /> Generate Patch Preview</button>
        {(implementRequirement.error || suggest.error) && <p className="error">{implementRequirement.error || suggest.error}</p>}
      </Card>
      <Card title="Human Approval UI" tone="approval">
        {state.activePatch ? (
          <>
            <ReportViewer html={state.patchReport?.html} downloadLinks={state.patchReport?.downloadLinks} raw={state.activePatch} />
            <pre className="diff">{state.activePatch.diff}</pre>
            <div className="row">
              <button className="approve" onClick={() => decide.run("approved")}><Check size={17} /> Approve</button>
              <button className="secondary" onClick={() => decide.run("edited")}><FileDiff size={17} /> Apply Edited</button>
              <button className="danger" onClick={() => decide.run("rejected")}><X size={17} /> Reject</button>
            </div>
          </>
        ) : (
          <p className="muted">Generate a patch to see before/after diff, risk, rollback note, and approval controls.</p>
        )}
      </Card>
    </div>
  );
}
