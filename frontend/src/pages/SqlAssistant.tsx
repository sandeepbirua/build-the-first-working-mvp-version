import { Sparkles } from "lucide-react";
import { ReportViewer } from "../components/ReportViewer";
import { Card, Field } from "../components/Primitives";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { api } from "../services/api";
import type { PageProps } from "../types";

export function SqlAssistant({ state, setState }: PageProps) {
  const question = state.question ?? "Show latest orders with payment status";
  const connectionString = state.dbConnectionString ?? "";
  const action = useAsyncAction(async () => {
    const result = await api("/api/database/sql?debug=true", { mode: "generate", question, schema: state.schema ?? {} });
    setState((current) => ({ ...current, sql: result.data.raw, sqlReport: result.data, question }));
  });
  const loadProjectDb = useAsyncAction(async () => {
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
      <Card title="SQL Assistant Chat">
        <Field label="Database question" rows={5} value={question} onChange={(value) => setState((current) => ({ ...current, question: value }))} />
        <Field label="Connection string" rows={3} value={connectionString} onChange={(value) => setState((current) => ({ ...current, dbConnectionString: value }))} placeholder="Data Source=app.db or Server=.;Database=AppDb;Trusted_Connection=True" />
        <div className="row">
          <button className="secondary" onClick={() => loadProjectDb.run()} disabled={!state.scan}>Read Local DB From Project</button>
          <button className="secondary" onClick={() => connectDb.run()} disabled={!connectionString}>Connect DB</button>
          <button className="primary" onClick={() => action.run()}><Sparkles size={17} /> Generate SELECT</button>
        </div>
        {(loadProjectDb.error || connectDb.error || action.error) && <p className="error">{loadProjectDb.error || connectDb.error || action.error}</p>}
        {!state.schema && <p className="muted">For best SQL answers, scan the project first, then read the local database connection string from project config.</p>}
      </Card>
      <Card title="Safe SQL Draft">
        {state.sqlReport ? <ReportViewer html={state.sqlReport.html} downloadLinks={state.sqlReport.downloadLinks} raw={state.sql} /> : <p className="muted">Generated queries require approval before execution. Destructive SQL is blocked.</p>}
      </Card>
    </div>
  );
}
