import { useState } from "react";
import { ApiError } from "./api/client";

type SubmitState =
  | { kind: "idle" }
  | { kind: "saving" }
  | { kind: "error"; error: ApiError; retry: () => void };

/** Send something once, and keep the error so it can be shown and retried. */
export function useSubmit(): {
  state: SubmitState;
  submit: (send: () => Promise<void>) => void;
} {
  const [state, setState] = useState<SubmitState>({ kind: "idle" });

  async function run(send: () => Promise<void>) {
    setState({ kind: "saving" });
    try {
      await send();
      setState({ kind: "idle" });
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setState({ kind: "error", error, retry: () => void run(send) });
    }
  }

  return { state, submit: (send) => void run(send) };
}
