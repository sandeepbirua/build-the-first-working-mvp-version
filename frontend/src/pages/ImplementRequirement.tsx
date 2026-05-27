import { Check, FileDiff, X } from "lucide-react";
import { ReportViewer } from "../components/ReportViewer";
import { Card, Field } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function ImplementRequirement({ state, setState }: PageProps) {
  const requirement = state.requirementToImplement ?? "";
  const target = state.patchFile ?? "";
  const proposed = state.patchProposed ?? "";

  const analyze = useAsyncAction(async () => {
    if (!state.projectId) throw new Error("Scan a project first.");
    const result = await api("/api/requirements/analyze", {
      projectId: state.projectId,
      requirement,
      targetFile: target,
    });
    setState((current) => ({
      ...current,
      requirementAnalysis: result.data,
      patchFile: result.data.selectedFile?.filePath ?? current.patchFile,
    }));
  });

  const generate = useAsyncAction(async () => {
    if (!state.projectId) throw new Error("Scan a project first.");
    const selectedTarget = target || state.requirementAnalysis?.selectedFile?.filePath || "";
    if (!selectedTarget) throw new Error("Select a target file before generating the patch.");
    const result = await api("/api/requirements/generate-patch", {
      projectId: state.projectId,
      requirement,
      targetFile: selectedTarget,
    });
    setState((current) => ({ ...current, activePatch: result.data, patchReport: null }));
  });

  const decide = useAsyncAction(async (decision: "approved" | "rejected" | "edited") => {
    if (!state.activePatch?.id) return;
    if (decision === "rejected") {
      const result = await api(`/api/patches/${state.activePatch.id}/reject`, {});
      setState((current) => ({ ...current, activePatch: result.data }));
      return;
    }
    const result = await api(`/api/patches/${state.activePatch.id}/approve`, { projectRoot: state.scan?.root ?? "" });
    setState((current) => ({ ...current, activePatch: result.data }));
  });

  return (
    <div className="grid two">
      <Card title="Implement Requirement">
        <Field
          label="Requirement"
          rows={8}
          value={requirement}
          onChange={(value) => setState((current) => ({ ...current, requirementToImplement: value }))}
          placeholder="Example: Improve the login page by adding validation, error handling, and clear loading states."
        />
        <Field
          label="Optional target file"
          rows={2}
          value={target}
          onChange={(value) => setState((current) => ({ ...current, patchFile: value }))}
          placeholder="Leave empty to let DevPilot create a new generated feature file."
        />
        <div className="row">
          <button className="secondary" onClick={() => analyze.run()} disabled={!requirement || !state.projectId}>Analyze Requirement</button>
          <button className="primary" onClick={() => generate.run()} disabled={!requirement || !state.projectId}>
            <FileDiff size={17} /> Generate Patch
          </button>
        </div>
        {!state.projectId && <p className="muted">Run Project Scanner first so DevPilot knows the project root and primary language.</p>}
        {(analyze.error || generate.error) && <p className="error">{analyze.error || generate.error}</p>}
        {state.requirementAnalysis && (
          <div className="analysisPanel">
            <h3>Requirement Understanding</h3>
            <p>{state.requirementAnalysis.requirementUnderstanding}</p>
            <h3>Impacted Files</h3>
            {state.requirementAnalysis.impactedFiles?.length ? (
              <table className="uiTable">
                <thead><tr><th>File</th><th>Confidence</th><th>Reason</th><th></th></tr></thead>
                <tbody>
                  {state.requirementAnalysis.impactedFiles.map((file: any) => (
                    <tr key={file.filePath}>
                      <td>{file.relativePath}</td>
                      <td>{file.confidence}</td>
                      <td>{file.reason}</td>
                      <td><button className="secondary" onClick={() => setState((current) => ({ ...current, patchFile: file.filePath }))}>Select</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : <p className="muted">{state.requirementAnalysis.clarificationQuestion}</p>}
            <h3>Recommended Approach</h3>
            <p>{state.requirementAnalysis.recommendedApproach}</p>
          </div>
        )}
      </Card>
      <Card title="Review and Approve" tone="approval">
        {state.activePatch ? (
          <>
            <div className="patchMeta">
              <strong>Status: {state.activePatch.status}</strong>
              <span>Risk: {state.activePatch.risk}</span>
              <span>{state.activePatch.explanation}</span>
              {state.activePatch.applyResult && <span>{state.activePatch.applyResult}</span>}
            </div>
            <pre className="diff">{state.activePatch.diff}</pre>
            {state.activePatch.actualDiff?.diff && (
              <>
                <h3>Actual {state.activePatch.actualDiff.type} diff after apply</h3>
                <pre className="diff">{state.activePatch.actualDiff.diff}</pre>
              </>
            )}
            <Field
              label="Optional edited content to apply"
              rows={8}
              value={proposed}
              onChange={(value) => setState((current) => ({ ...current, patchProposed: value }))}
              placeholder="Paste edited final file content here only if you want to override the proposal."
            />
            <div className="row">
              <button className="approve" onClick={() => decide.run("approved")} disabled={state.activePatch.status === "applied"}><Check size={17} /> Approve and Apply</button>
              <button className="secondary" onClick={() => decide.run("edited")}><FileDiff size={17} /> Apply Edited</button>
              <button className="danger" onClick={() => decide.run("rejected")}><X size={17} /> Reject</button>
            </div>
            {decide.error && <p className="error">{decide.error}</p>}
          </>
        ) : (
          <p className="muted">Generated code appears here as a patch preview. Nothing is written until approval.</p>
        )}
      </Card>
    </div>
  );
}
