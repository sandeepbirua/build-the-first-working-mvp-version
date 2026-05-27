import { ReportViewer } from "../components/ReportViewer";
import { Card, Empty } from "../components/Primitives";
import type { PageProps } from "../types";

export function ArchitectureViewer({ state }: PageProps) {
  return (
    <div className="grid two">
      <Card title="Code Architecture Viewer">
        {state.scan ? <ReportViewer html={state.scan.report?.html} projectId={state.scan.project_id} raw={state.scan} /> : <Empty text="Run Project Scanner first." />}
      </Card>
      <Card title="Code-to-DB Mapping">
        {state.scan?.db_references?.length ? (
          <table className="uiTable">
            <thead><tr><th>File</th><th>Signals</th><th>Observation</th></tr></thead>
            <tbody>{state.scan.db_references.map((ref: any) => <tr key={ref.file}><td>{ref.file}</td><td>{ref.signals.join(", ")}</td><td>Review data access safety and ownership.</td></tr>)}</tbody>
          </table>
        ) : <Empty text="Database references appear after scanning code." />}
      </Card>
    </div>
  );
}
