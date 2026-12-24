import type { ReactNode } from "react";
import type { ApiError } from "../api/client";

type Props = {
  error: ApiError;
  onRetry: () => void;
  children?: ReactNode;
};

export function ErrorBox({ error, onRetry, children }: Props) {
  return (
    <div
      role="alert"
      className="rounded border border-red-600 bg-red-50 p-4 text-red-900"
    >
      <p className="break-words">{error.message}</p>
      {children}
      {error.requestId && (
        <p className="mt-2 text-sm break-all">Request ID: {error.requestId}</p>
      )}
      {error.canRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-3 min-h-11 rounded bg-red-800 px-4 text-white"
        >
          Try again
        </button>
      )}
    </div>
  );
}
