import { ReportViewer } from "../components/ReportViewer";
import { Card } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function ImpactAnalysis({ state, setState }: PageProps) {
  const action = useAsyncAction(async () => {
    const result = await api("/api/agents/impact?debug=true", { requirement: state.story ?? "", scan: state.scan ?? {}, schema: state.schema ?? {} });
    setState((current) => ({ ...current, impact: result.data.raw, impactReport: result.data }));
  });
  return (
    <Card title="Code Impact Agent">
      <button className="primary" onClick={() => action.run()}>Analyze Impact</button>
      {state.impactReport ? <ReportViewer html={state.impactReport.html} downloadLinks={state.impactReport.downloadLinks} raw={state.impact} /> : <p className="muted">Find impacted files, modules, tables, confidence scores, and reasons.</p>}
    </Card>
  );
}
