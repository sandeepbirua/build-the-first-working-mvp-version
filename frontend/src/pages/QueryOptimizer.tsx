import { ReportViewer } from "../components/ReportViewer";
import { Card, Field } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function QueryOptimizer({ state, setState }: PageProps) {
  const sqlText = state.sqlText ?? state.sql?.sql ?? "SELECT * FROM orders WHERE status = 'FAILED';";
  const action = useAsyncAction(async () => {
    const result = await api("/api/database/sql?debug=true", { mode: "optimize", sql: sqlText, schema: state.schema ?? {} });
    setState((current) => ({ ...current, optimization: result.data.raw, optimizationReport: result.data, sqlText } as any));
  });
  return (
    <Card title="Query Optimizer">
      <Field label="SQL query" rows={8} value={sqlText} onChange={(value) => setState((current) => ({ ...current, sqlText: value }))} />
      <button className="primary" onClick={() => action.run()}>Analyze Query</button>
      {(state as any).optimizationReport && <ReportViewer html={(state as any).optimizationReport.html} downloadLinks={(state as any).optimizationReport.downloadLinks} raw={state.optimization} />}
    </Card>
  );
}
