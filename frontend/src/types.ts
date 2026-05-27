import type React from "react";

export type PageKey =
  | "dashboard"
  | "scanner"
  | "scan-report"
  | "implement"
  | "jira"
  | "business"
  | "architecture"
  | "database"
  | "sql"
  | "optimizer"
  | "impact"
  | "patches"
  | "comment"
  | "testing"
  | "unit-tests"
  | "coverage"
  | "api-tests"
  | "test-cases";

export type AppState = {
  projectPath?: string;
  projectId?: string;
  scan?: any;
  scanDocument?: any;
  scanReportHtml?: string;
  jiraReport?: any;
  databaseReport?: any;
  sqlReport?: any;
  businessReport?: any;
  impactReport?: any;
  testingReport?: any;
  coverageReport?: any;
  patchReport?: any;
  jiraCommentReport?: any;
  story?: string;
  jira?: any;
  ddl?: string;
  schema?: any;
  sql?: any;
  impact?: any;
  testing?: any;
  patches?: any;
  business?: any;
  question?: string;
  sqlText?: string;
  optimization?: any;
  optimizationReport?: any;
  activePatch?: any;
  requirementAnalysis?: any;
  chatReferencedFiles?: any[];
  chatNextActions?: string[];
  patchFile?: string;
  patchInstructions?: string;
  patchProposed?: string;
  requirementToImplement?: string;
  dbConnectionString?: string;
  jiraComment?: any;
  coverage?: any;
};

export type PageProps = {
  state: AppState;
  setState: React.Dispatch<React.SetStateAction<AppState>>;
};
