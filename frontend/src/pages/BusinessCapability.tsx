import { ReportViewer } from "../components/ReportViewer";
import { Card } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function BusinessCapability({ state, setState }: PageProps) {
  const action = useAsyncAction(async () => {
    const result = await api("/api/agents/business-capability?debug=true", { jira: state.jira, scan: state.scan, schema: state.schema });
    setState((current) => ({ ...current, business: result.data.raw, businessReport: result.data }));
  });
  return (
    <Card title="Business Capability View">
      <button className="primary" onClick={() => action.run()}>Generate Capability Map</button>
      {state.businessReport ? <ReportViewer html={state.businessReport.html} downloadLinks={state.businessReport.downloadLinks} raw={state.business} /> : <p className="muted">Combines Jira, code architecture, and database schema into a simple business flow.</p>}
    </Card>
  );
}
