import type React from "react";
import type { LucideIcon } from "lucide-react";
import type { PageKey } from "../types";

type NavItem = readonly [string, PageKey, LucideIcon];

export function Shell({
  children,
  dark,
  nav,
  page,
  setPage,
  actions,
}: {
  children: React.ReactNode;
  dark: boolean;
  nav: readonly NavItem[];
  page: PageKey;
  setPage: (page: PageKey) => void;
  actions: React.ReactNode;
}) {
  return (
    <div className={dark ? "app dark" : "app"}>
      <aside className="sidebar">
        <div className="brand">
          <div className="mark">D</div>
          <div>
            <strong>DevPilot AI</strong>
            <span>Enterprise Copilot</span>
          </div>
        </div>
        <nav>
          {nav.map(([label, key, Icon]) => (
            <button key={key} className={page === key ? "active" : ""} onClick={() => setPage(key)} title={label}>
              <Icon size={17} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      </aside>
      <main>
        <header className="topbar">
          <div>
            <h1>DevPilot AI</h1>
            <p>Project intelligence, SQL guidance, test planning, and approval-gated code changes.</p>
          </div>
          {actions}
        </header>
        <section className="content">{children}</section>
      </main>
    </div>
  );
}
