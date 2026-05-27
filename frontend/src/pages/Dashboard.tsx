import { Card, Stat } from "../components/Primitives";
import type { PageProps } from "../types";

export function Dashboard({ state }: PageProps) {
  return (
    <div className="grid two">
      <Card title="Command Center">
        <div className="stats">
          <Stat label="Scanned files" value={state.scan?.file_count ?? 0} />
          <Stat label="Schema tables" value={state.schema?.tables?.length ?? 0} />
          <Stat label="Impacted files" value={state.impact?.impacted_files?.length ?? 0} />
          <Stat label="Patch status" value={state.patches?.pending?.length ?? 0} />
        </div>
      </Card>
      <Card title="Approval Posture" tone="accent">
        <p>Code patches and SQL execution are approval-gated. Destructive SQL is blocked in the MVP execution adapter.</p>
      </Card>
      <Card title="Agent Coverage">
        <ul className="checklist">
          <li>Architecture, Jira, business capability, database, SQL, impact, refactoring, patch, Jira comment, and testing agents.</li>
          <li>Plugin-style backend modules for language, DB, testing, and workflow adapters.</li>
        </ul>
      </Card>
      <Card title="Current Flow">
        <p className="muted">Scan a project, analyze a Jira story, read schema metadata, run impact analysis, generate testing intelligence, then preview and approve patches.</p>
      </Card>
    </div>
  );
}
