import type React from "react";

export function ReportSection({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="reportCard">
      <h2>{title}</h2>
      {children}
    </section>
  );
}
