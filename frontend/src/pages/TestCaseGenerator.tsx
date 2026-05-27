import { Card } from "../components/Primitives";
import type { PageProps } from "../types";

export function TestCaseGenerator({ state }: PageProps) {
  return (
    <Card title="Test Case Generator">
      <table className="uiTable">
        <thead><tr><th>Area</th><th>Priority</th><th>Status</th></tr></thead>
        <tbody>
          {(state.testing?.coverage_matrix ?? [
            { area: "Positive scenarios", priority: "P0", status: "Run Testing Dashboard first" },
            { area: "Negative scenarios", priority: "P0", status: "pending" },
            { area: "Boundary conditions", priority: "P1", status: "pending" },
            { area: "Security scenarios", priority: "P1", status: "pending" },
          ]).map((row: any) => <tr key={row.area}><td>{row.area}</td><td>{row.priority}</td><td>{row.status}</td></tr>)}
        </tbody>
      </table>
    </Card>
  );
}
