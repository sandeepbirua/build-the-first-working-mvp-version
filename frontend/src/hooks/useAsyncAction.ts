import { useState } from "react";

export function useAsyncAction<T extends unknown[]>(action: (...args: T) => Promise<void>) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function run(...args: T) {
    setBusy(true);
    setError("");
    try {
      await action(...args);
    } catch (error) {
      setError(error instanceof Error ? error.message : "Unexpected error");
    } finally {
      setBusy(false);
    }
  }

  return { busy, error, run };
}
