import { ReportViewer } from "../components/ReportViewer";
import { Card } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function CoverageAnalysis({ state, setState }: PageProps) {
  const action = useAsyncAction(async () => {
    const result = await api("/api/agents/coverage?debug=true", { scan: state.scan ?? {} });
    setState((current) => ({ ...current, coverage: result.data.raw, coverageReport: result.data }));
  });
  return (
    <Card title="Coverage Analyzer">
      <button className="primary" onClick={() => action.run()}>Analyze Coverage Signals</button>
      {state.coverageReport ? <ReportViewer html={state.coverageReport.html} downloadLinks={state.coverageReport.downloadLinks} raw={state.coverage} /> : <p className="muted">Identifies test layer presence and coverage risk. Native coverage adapters are the next production step.</p>}
    </Card>
  );
}
