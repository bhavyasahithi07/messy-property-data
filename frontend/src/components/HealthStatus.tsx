import { useEffect, useState } from "react";
import { ApiError } from "../api/client";
import { getHealth, type Health } from "../api/health";

type State =
  | { kind: "loading" }
  | { kind: "ok"; health: Health }
  | { kind: "error"; error: ApiError };

export function HealthStatus() {
  const [state, setState] = useState<State>({ kind: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function load() {
      try {
        const health = await getHealth(controller.signal);
        if (controller.signal.aborted) return;
        setState({ kind: "ok", health });
      } catch (error) {
        if (controller.signal.aborted) return;
        if (!(error instanceof ApiError)) throw error;
        setState({ kind: "error", error });
      }
    }

    void load();
    return () => {
      controller.abort();
    };
  }, [attempt]);

  function retry() {
    setState({ kind: "loading" });
    setAttempt((current) => current + 1);
  }

  if (state.kind === "loading") {
    return (
      <p role="status" className="rounded border border-slate-300 p-4">
        Checking the database…
      </p>
    );
  }

  if (state.kind === "ok") {
    return (
      <p
        role="status"
        className="rounded border border-green-600 bg-green-50 p-4 text-green-900"
      >
        Database: {state.health.database}
      </p>
    );
  }

  return (
    <div
      role="alert"
      className="rounded border border-red-600 bg-red-50 p-4 text-red-900"
    >
      <p>{state.error.message}</p>
      {state.error.requestId && (
        <p className="mt-2 text-sm break-all">
          Request ID: {state.error.requestId}
        </p>
      )}
      {state.error.canRetry && (
        <button
          type="button"
          onClick={retry}
          className="mt-3 min-h-11 rounded bg-red-800 px-4 text-white"
        >
          Try again
        </button>
      )}
    </div>
  );
}
