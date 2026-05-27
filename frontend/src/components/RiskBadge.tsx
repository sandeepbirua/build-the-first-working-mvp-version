export function RiskBadge({ level }: { level: string }) {
  return <span className={`riskBadge ${level.toLowerCase()}`}>{level}</span>;
}
