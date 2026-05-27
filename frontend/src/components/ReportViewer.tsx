import { DownloadReportButton } from "./DownloadReportButton";
import { ReportSection } from "./ReportSection";

export function ReportViewer({
  html,
  projectId,
  downloadLinks,
  raw,
}: {
  html?: string;
  projectId?: string;
  downloadLinks?: Record<string, string>;
  raw?: unknown;
}) {
  async function copyReport() {
    if (html) {
      await navigator.clipboard.writeText(html.replace(/<[^>]+>/g, " "));
    }
  }

  if (!html) {
    return (
      <ReportSection title="Project Scan Report">
        <p className="muted">Run a project scan to generate the enterprise report.</p>
      </ReportSection>
    );
  }

  return (
    <div className="reportShell">
      <div className="reportToolbar">
        <div>
          <strong>Enterprise Project Scan Report</strong>
          <span>Readable document output generated from structured scanner data.</span>
        </div>
        <div className="row">
          <button className="secondary" onClick={copyReport}>Copy</button>
          <DownloadReportButton projectId={projectId} reportUrl={downloadLinks?.markdown} format="markdown" />
          <DownloadReportButton projectId={projectId} reportUrl={downloadLinks?.html} format="html" />
          <DownloadReportButton projectId={projectId} reportUrl={downloadLinks?.docx} format="docx" />
          <button className="secondary" disabled title="PDF export is planned after server-side PDF renderer is added">PDF</button>
        </div>
      </div>
      <div className="reportFrame" dangerouslySetInnerHTML={{ __html: html }} />
      {raw ? (
        <details className="debugRaw">
          <summary>Advanced: View Raw JSON</summary>
          <pre className="json">{JSON.stringify(raw, null, 2)}</pre>
        </details>
      ) : null}
    </div>
  );
}
