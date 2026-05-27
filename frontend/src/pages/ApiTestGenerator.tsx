import { Card } from "../components/Primitives";
import type { PageProps } from "../types";

export function ApiTestGenerator({ state }: PageProps) {
  const endpoints = state.scan?.entry_points ?? [];
  return (
    <Card title="API Test Generator">
      <h3>Endpoint Candidates</h3>
      {endpoints.length ? <ul className="checklist">{endpoints.map((item: string) => <li key={item}>{item}</li>)}</ul> : <p className="muted">Run Project Scanner to detect endpoint candidates.</p>}
      <h3>Validation Tests</h3>
      <ul className="checklist">
        <li>Status code contract</li>
        <li>Response schema</li>
        <li>Authorization boundary</li>
        <li>Validation errors</li>
      </ul>
      <p className="muted">Postman collection status: draft. Use realistic but non-secret sample data.</p>
    </Card>
  );
}
