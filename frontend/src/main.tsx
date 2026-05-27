import React, { useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Bot,
  Boxes,
  ClipboardCheck,
  Code2,
  Database,
  FileCode2,
  GitPullRequest,
  LayoutDashboard,
  ListChecks,
  Moon,
  Network,
  SearchCode,
  ShieldCheck,
  Sparkles,
  Sun,
  TestTube2,
  Wand2,
} from "lucide-react";
import "./styles.css";
import { api } from "./services/api";
import type { AppState, PageKey } from "./types";
import { Dashboard } from "./pages/Dashboard";
import { ProjectScanner } from "./pages/ProjectScanner";
import { ProjectScanReport } from "./pages/ProjectScanReport";
import { ImplementRequirement } from "./pages/ImplementRequirement";
import { JiraAnalyzer } from "./pages/JiraAnalyzer";
import { BusinessCapability } from "./pages/BusinessCapability";
import { ArchitectureViewer } from "./pages/ArchitectureViewer";
import { DatabaseExplorer } from "./pages/DatabaseExplorer";
import { SqlAssistant } from "./pages/SqlAssistant";
import { QueryOptimizer } from "./pages/QueryOptimizer";
import { ImpactAnalysis } from "./pages/ImpactAnalysis";
import { PatchReview } from "./pages/PatchReview";
import { JiraComment } from "./pages/JiraComment";
import { TestingDashboard } from "./pages/TestingDashboard";
import { UnitTestReview } from "./pages/UnitTestReview";
import { CoverageAnalysis } from "./pages/CoverageAnalysis";
import { ApiTestGenerator } from "./pages/ApiTestGenerator";
import { TestCaseGenerator } from "./pages/TestCaseGenerator";
import { Shell } from "./layouts/Shell";

const nav = [
  ["Dashboard", "dashboard", LayoutDashboard],
  ["Project Scanner", "scanner", SearchCode],
  ["Scan Report", "scan-report", FileCode2],
  ["Implement Requirement", "implement", Wand2],
  ["Jira Analyzer", "jira", ClipboardCheck],
  ["Business Capability", "business", Boxes],
  ["Architecture", "architecture", Network],
  ["Database Explorer", "database", Database],
  ["SQL Assistant", "sql", Sparkles],
  ["Query Optimizer", "optimizer", Code2],
  ["Impact Analysis", "impact", GitPullRequest],
  ["Patch Review", "patches", ShieldCheck],
  ["Jira Comment", "comment", FileCode2],
  ["Testing", "testing", TestTube2],
  ["Unit Test Review", "unit-tests", ListChecks],
  ["Coverage", "coverage", Bot],
  ["API Tests", "api-tests", Code2],
  ["Test Cases", "test-cases", ListChecks],
] as const;

function App() {
  const [page, setPage] = useState<PageKey>("dashboard");
  const [dark, setDark] = useState(true);
  const [state, setState] = useState<AppState>({ story: sampleStory, ddl: sampleDdl });

  const pageProps = { state, setState };
  const pageView = useMemo(() => {
    switch (page) {
      case "scanner":
        return <ProjectScanner {...pageProps} />;
      case "scan-report":
        return <ProjectScanReport {...pageProps} />;
      case "implement":
        return <ImplementRequirement {...pageProps} />;
      case "jira":
        return <JiraAnalyzer {...pageProps} />;
      case "business":
        return <BusinessCapability {...pageProps} />;
      case "architecture":
        return <ArchitectureViewer {...pageProps} />;
      case "database":
        return <DatabaseExplorer {...pageProps} />;
      case "sql":
        return <SqlAssistant {...pageProps} />;
      case "optimizer":
        return <QueryOptimizer {...pageProps} />;
      case "impact":
        return <ImpactAnalysis {...pageProps} />;
      case "patches":
        return <PatchReview {...pageProps} />;
      case "comment":
        return <JiraComment {...pageProps} />;
      case "testing":
        return <TestingDashboard {...pageProps} />;
      case "unit-tests":
        return <UnitTestReview {...pageProps} />;
      case "coverage":
        return <CoverageAnalysis {...pageProps} />;
      case "api-tests":
        return <ApiTestGenerator {...pageProps} />;
      case "test-cases":
        return <TestCaseGenerator {...pageProps} />;
      default:
        return <Dashboard {...pageProps} />;
    }
  }, [page, state]);

  return (
    <Shell
      dark={dark}
      nav={nav}
      page={page}
      setPage={setPage}
      actions={
        <button className="iconButton" onClick={() => setDark((value) => !value)} title="Toggle theme">
          {dark ? <Sun size={18} /> : <Moon size={18} />}
        </button>
      }
    >
      {pageView}
      <AgentChat state={state} setPage={setPage} setState={setState} />
    </Shell>
  );
}

function AgentChat({
  state,
  setPage,
  setState,
}: {
  state: AppState;
  setPage: (page: PageKey) => void;
  setState: React.Dispatch<React.SetStateAction<AppState>>;
}) {
  const [message, setMessage] = useState("What should I do next?");
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);

  async function ask() {
    setBusy(true);
    try {
      if (!state.projectId) {
        setAnswer("Scan a project first. I need a projectId before I can answer using your actual files.");
        setBusy(false);
        return;
      }
      const result = await api("/api/chat/message", { projectId: state.projectId, message });
      setAnswer(result.data.answer);
      setState((current) => ({ ...current, chatReferencedFiles: result.data.referencedFiles, chatNextActions: result.data.nextActions }));
    } catch (error) {
      setAnswer(error instanceof Error ? error.message : "DevPilot API is not reachable. Check backend terminal.");
    } finally {
      setBusy(false);
    }
  }

  function sendToImplementation() {
    setState((current) => ({ ...current, requirementToImplement: message }));
    setPage("implement");
  }

  return (
    <aside className="agentPanel">
      <div className="panelTitle"><Bot size={17} /> Agent Chat</div>
      <textarea value={message} onChange={(event) => setMessage(event.target.value)} />
      <button className="primary" onClick={ask} disabled={busy}>{busy ? "Thinking..." : "Ask DevPilot"}</button>
      <button className="secondary" onClick={sendToImplementation}>Implement This</button>
      {answer && <p className="muted">{answer}</p>}
      {state.chatReferencedFiles?.length ? (
        <div className="chatRefs">
          <strong>Referenced files</strong>
          {state.chatReferencedFiles.slice(0, 4).map((file: any) => (
            <span key={file.relativePath}>{file.relativePath} ({file.confidence})</span>
          ))}
        </div>
      ) : null}
      {state.chatNextActions?.length ? (
        <div className="chatRefs">
          <strong>Next actions</strong>
          {state.chatNextActions.map((action) => <span key={action}>{action}</span>)}
        </div>
      ) : null}
    </aside>
  );
}

const sampleStory = `As an operations manager, I want to view recent customer orders with payment status so that I can investigate failed fulfillment.

Acceptance Criteria:
- User should filter by order date and status.
- Given a failed payment, then the UI should show a clear failure reason.
- Only authorized operations users can access the report.`;

const sampleDdl = `CREATE TABLE customers (
  id INTEGER PRIMARY KEY,
  email VARCHAR(255) NOT NULL,
  created_at TIMESTAMP
);

CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER REFERENCES customers(id),
  status VARCHAR(50) NOT NULL,
  payment_status VARCHAR(50),
  created_at TIMESTAMP
);`;

createRoot(document.getElementById("root")!).render(<App />);
