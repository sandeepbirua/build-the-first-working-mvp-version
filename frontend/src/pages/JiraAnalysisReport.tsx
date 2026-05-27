import { ReportViewer } from "../components/ReportViewer";
import type { PageProps } from "../types";

export function JiraAnalysisReport({ state }: PageProps) {
  return <ReportViewer html={state.jiraReport?.html} downloadLinks={state.jiraReport?.downloadLinks} raw={state.jira} />;
}
