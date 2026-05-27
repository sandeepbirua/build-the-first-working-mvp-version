import { ReportViewer } from "../components/ReportViewer";
import { Card } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function TestingDashboard({ state, setState }: PageProps) {
  const action = useAsyncAction(async () => {
    const result = await api("/api/agents/testing?debug=true", { requirement: state.story ?? "", impact: state.impact ?? {}, scan: state.scan ?? {}, project_path: state.projectPath ?? state.scan?.root ?? "" });
    setState((current) => ({ ...current, testing: result.data.raw, testingReport: result.data }));
  });
  const runTests = useAsyncAction(async () => {
    const result = await api("/api/agents/testing/run?debug=true", {
      requirement: state.story ?? "",
      impact: state.impact ?? {},
      scan: state.scan ?? {},
      project_path: state.projectPath ?? state.scan?.root ?? "",
      approved: true,
    });
    setState((current) => ({ ...current, testing: result.data.raw, testingReport: result.data }));
  });
  return (
    <Card title="Testing Intelligence Agent">
      <div className="row">
        <button className="primary" onClick={() => action.run()}>Discover or Generate Test Cases</button>
        <button className="secondary" onClick={() => runTests.run()} disabled={!state.scan && !state.projectPath}>Run Existing Tests</button>
      </div>
      {(action.error || runTests.error) && <p className="error">{action.error || runTests.error}</p>}
      {state.testingReport ? <ReportViewer html={state.testingReport.html} downloadLinks={state.testingReport.downloadLinks} raw={state.testing} /> : <p className="muted">Generates unit, integration, API, edge case, regression, and coverage matrix guidance.</p>}
    </Card>
  );
}
