import { ReportViewer } from "../components/ReportViewer";
import type { PageProps } from "../types";

export function ProjectScanReport({ state }: PageProps) {
  return <ReportViewer html={state.scan?.report?.html ?? state.scanReportHtml} projectId={state.scan?.project_id} />;
}
