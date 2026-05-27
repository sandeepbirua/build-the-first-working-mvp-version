const configuredBase = import.meta.env.VITE_API_BASE;
const fallbackBases = [
  configuredBase,
  "http://127.0.0.1:8000",
  "http://127.0.0.1:8765",
  "http://127.0.0.1:8010",
].filter(Boolean) as string[];

export async function api(path: string, body?: unknown) {
  const errors: string[] = [];
  for (const base of fallbackBases) {
    try {
      const response = await fetch(`${base}${path}`, {
        method: body ? "POST" : "GET",
        headers: body ? { "Content-Type": "application/json" } : undefined,
        body: body ? JSON.stringify(body) : undefined,
      });
      if (!response.ok) {
        const text = await response.text();
        throw new Error(text);
      }
      return response.json();
    } catch (error) {
      errors.push(`${base}: ${error instanceof Error ? error.message : "request failed"}`);
    }
  }
  throw new Error(`DevPilot API is not reachable. Tried ${errors.join(" | ")}`);
}
