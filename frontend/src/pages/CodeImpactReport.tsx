import { ReportViewer } from "../components/ReportViewer";
import type { PageProps } from "../types";

export function CodeImpactReport({ state }: PageProps) {
  return <ReportViewer html={state.impactReport?.html} downloadLinks={state.impactReport?.downloadLinks} raw={state.impact} />;
}
