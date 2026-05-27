import { ReportViewer } from "../components/ReportViewer";
import type { PageProps } from "../types";

export function DatabaseReport({ state }: PageProps) {
  return <ReportViewer html={state.databaseReport?.html} downloadLinks={state.databaseReport?.downloadLinks} raw={state.schema} />;
}
