import { Database } from "lucide-react";
import { ReportViewer } from "../components/ReportViewer";
import { Card, Field } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function DatabaseExplorer({ state, setState }: PageProps) {
  const ddl = state.ddl ?? "";
  const connectionString = state.dbConnectionString ?? "";
  const action = useAsyncAction(async () => {
    const result = await api("/api/database/schema?debug=true", { dialect: "ddl", ddl });
    setState((current) => ({ ...current, schema: result.data.raw, databaseReport: result.data }));
  });
  const projectDb = useAsyncAction(async () => {
    const result = await api("/api/database/from-project?debug=true", { scan: state.scan ?? {} });
    setState((current) => ({ ...current, schema: result.data.raw, databaseReport: result.data }));
  });
  const connectDb = useAsyncAction(async () => {
    const result = await api("/api/database/schema?debug=true", {
      dialect: "connection",
      connection_string: connectionString,
      project_root: state.scan?.root ?? state.projectPath ?? "",
    });
    setState((current) => ({ ...current, schema: result.data.raw, databaseReport: result.data }));
  });
  return (
    <div className="grid two">
      <Card title="Database Schema Reader">
        <Field label="DDL or schema export" rows={14} value={ddl} onChange={(value) => setState((current) => ({ ...current, ddl: value }))} />
        <Field label="Connection string" rows={3} value={connectionString} onChange={(value) => setState((current) => ({ ...current, dbConnectionString: value }))} placeholder="Data Source=app.db or Server=.;Database=AppDb;Trusted_Connection=True" />
        <div className="row">
          <button className="primary" onClick={() => action.run()}><Database size={17} /> Read Pasted Schema</button>
          <button className="secondary" onClick={() => projectDb.run()} disabled={!state.scan}>Read DB From Project</button>
          <button className="secondary" onClick={() => connectDb.run()} disabled={!connectionString}>Connect With String</button>
        </div>
        {(action.error || projectDb.error || connectDb.error) && <p className="error">{action.error || projectDb.error || connectDb.error}</p>}
        {!state.scan && <p className="muted">Run Project Scanner first to discover connection strings from config files.</p>}
      </Card>
      <Card title="Schema Metadata">
        {state.databaseReport ? <ReportViewer html={state.databaseReport.html} downloadLinks={state.databaseReport.downloadLinks} raw={state.schema} /> : <p className="muted">Supports pasted DDL and SQLite metadata in this MVP; server DB adapters are isolated for SQL Server, PostgreSQL, and MySQL.</p>}
      </Card>
    </div>
  );
}
