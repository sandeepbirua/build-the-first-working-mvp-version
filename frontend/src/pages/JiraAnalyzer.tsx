import { ClipboardCheck } from "lucide-react";
import { ReportViewer } from "../components/ReportViewer";
import { Card, Field } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function JiraAnalyzer({ state, setState }: PageProps) {
  const story = state.story ?? "";
  const action = useAsyncAction(async () => {
    const result = await api("/api/jira/analyze?debug=true", { story });
    setState((current) => ({ ...current, jira: result.data.raw, jiraReport: result.data }));
  });
  return (
    <div className="grid two">
      <Card title="Jira Story Paste Analyzer">
        <Field label="Jira story" rows={14} value={story} onChange={(value) => setState((current) => ({ ...current, story: value }))} />
        <button className="primary" onClick={() => action.run()}><ClipboardCheck size={17} /> Analyze Story</button>
      </Card>
      <Card title="Analysis">
        {state.jiraReport ? <ReportViewer html={state.jiraReport.html} downloadLinks={state.jiraReport.downloadLinks} raw={state.jira} /> : <p className="muted">Paste and analyze a story to extract requirements, edge cases, tests, and developer notes.</p>}
      </Card>
    </div>
  );
}
