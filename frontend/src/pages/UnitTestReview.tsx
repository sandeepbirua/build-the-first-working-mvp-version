import { Card } from "../components/Primitives";
import type { PageProps } from "../types";

export function UnitTestReview({ state }: PageProps) {
  return (
    <div className="grid two">
      <Card title="Unit Test Review">
        {state.testing ? (
          <>
            <h3>Generated Unit Test Cases</h3>
            <ul className="checklist">{state.testing.unit_tests?.map((item: string) => <li key={item}>{item}</li>)}</ul>
            <h3>Python pytest Preview</h3>
            <pre className="diff">{state.testing.sample_pytest}</pre>
            <h3>C# xUnit Preview</h3>
            <pre className="diff">{state.testing.sample_xunit}</pre>
          </>
        ) : <p className="muted">Run Testing Dashboard to generate readable, approval-gated unit test suggestions.</p>}
      </Card>
      <Card title="Review Standards">
        <ul className="checklist">
          <li>Arrange/Act/Assert structure</li>
          <li>Clear names and meaningful assertions</li>
          <li>Mocks at system boundaries</li>
          <li>No flaky timing or environment assumptions</li>
        </ul>
      </Card>
    </div>
  );
}
