import { ReportViewer } from "../components/ReportViewer";
import type { PageProps } from "../types";

export function TestingReport({ state }: PageProps) {
  return <ReportViewer html={state.testingReport?.html} downloadLinks={state.testingReport?.downloadLinks} raw={state.testing} />;
}
