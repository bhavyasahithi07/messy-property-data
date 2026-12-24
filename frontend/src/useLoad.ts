import { useEffect, useState } from "react";
import { ApiError } from "./api/client";

type LoadState<T> =
  | { kind: "loading" }
  | { kind: "ready"; data: T }
  | { kind: "error"; error: ApiError };

/**
 * Load something, and load it again when `key` changes or on retry. After a
 * retry, data that is already shown stays until the new data arrives.
 */
export function useLoad<T>(
  key: string,
  load: (signal: AbortSignal) => Promise<T>,
): { state: LoadState<T>; retry: () => void } {
  const [attempt, setAttempt] = useState(0);
  const request = `${key} ${String(attempt)}`;
  const [done, setDone] = useState<{
    key: string;
    request: string;
    state: LoadState<T>;
  }>();

  useEffect(() => {
    const controller = new AbortController();

    async function run() {
      try {
        const data = await load(controller.signal);
        if (controller.signal.aborted) return;
        setDone({ key, request, state: { kind: "ready", data } });
      } catch (error) {
        if (controller.signal.aborted) return;
        if (!(error instanceof ApiError)) throw error;
        setDone({ key, request, state: { kind: "error", error } });
      }
    }

    void run();
    return () => {
      controller.abort();
    };
    // `load` is new on every render, so `request` says when to load again.
  }, [request]);

  // An answer for another key must not show under this one.
  const canShow =
    done?.request === request ||
    (done?.key === key && done.state.kind === "ready");
  return {
    state: canShow ? done.state : { kind: "loading" },
    retry: () => {
      setAttempt((current) => current + 1);
    },
  };
}
