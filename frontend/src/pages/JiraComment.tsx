import { ReportViewer } from "../components/ReportViewer";
import { Card } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function JiraComment({ state, setState }: PageProps) {
  const action = useAsyncAction(async () => {
    const result = await api("/api/agents/jira-comment?debug=true", { jira: state.jira ?? {}, impact: state.impact ?? {}, schema: state.schema ?? {} });
    setState((current) => ({ ...current, jiraComment: result.data.raw, jiraCommentReport: result.data }));
  });
  return (
    <Card title="Jira Comment Draft Screen">
      <button className="primary" onClick={() => action.run()}>Generate Comment Draft</button>
      {state.jiraCommentReport ? <ReportViewer html={state.jiraCommentReport.html} downloadLinks={state.jiraCommentReport.downloadLinks} raw={state.jiraComment} /> : <p className="muted">Drafts are generated locally and require approval before Jira posting is added/enabled.</p>}
    </Card>
  );
}
