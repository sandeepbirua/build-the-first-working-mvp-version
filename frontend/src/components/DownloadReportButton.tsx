import { Download } from "lucide-react";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:8000";

export function DownloadReportButton({
  projectId,
  reportUrl,
  format,
}: {
  projectId?: string;
  reportUrl?: string;
  format: "markdown" | "html" | "docx" | "pdf";
}) {
  async function download() {
    if (!projectId && !reportUrl) return;
    const path = reportUrl ?? `/api/projects/${projectId}/scan-report?format=${format}`;
    const downloadUrl = path.startsWith("http") ? path : `${API_BASE}${path}`;
    const response = await fetch(downloadUrl);
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `devpilot-scan-report.${format === "markdown" ? "md" : format}`;
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <button className="secondary" onClick={download} disabled={!projectId && !reportUrl} title={`Download ${format.toUpperCase()} report`}>
      <Download size={16} /> {format.toUpperCase()}
    </button>
  );
}
