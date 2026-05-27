import { FolderSearch } from "lucide-react";
import { ReportViewer } from "../components/ReportViewer";
import { Card, Field } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function ProjectScanner({ state, setState }: PageProps) {
  const path = state.projectPath ?? "";
  const action = useAsyncAction(async () => {
    const result = await api("/api/projects/scan", { projectPath: path });
    setState((current) => ({
      ...current,
      projectId: result.data.projectId,
      scan: result.data.scan,
      scanDocument: result.data,
    }));
  });

  return (
    <div className="grid two">
      <Card title="Project Scanner">
        <Field label="Local project path" rows={2} value={path} onChange={(value) => setState((current) => ({ ...current, projectPath: value }))} placeholder="C:\\repos\\enterprise-api" />
        <button className="primary" onClick={() => action.run()} disabled={!path || action.busy}><FolderSearch size={17} /> {action.busy ? "Scanning..." : "Scan Project"}</button>
        {action.error && <p className="error">{action.error}</p>}
      </Card>
      <Card title="Report Preview">
        <ReportViewer html={state.scanDocument?.html} projectId={state.projectId} downloadLinks={state.scanDocument?.downloadLinks} raw={state.scan} />
      </Card>
    </div>
  );
}
