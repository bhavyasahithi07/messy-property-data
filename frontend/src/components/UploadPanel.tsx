import { type ChangeEvent, useState } from "react";
import { useNavigate } from "react-router";
import { ApiError } from "../api/client";
import { uploadFile } from "../api/imports";
import { ErrorBox } from "./ErrorBox";

type State =
  | { kind: "idle" }
  | { kind: "uploading"; file: File }
  | { kind: "error"; file: File; error: ApiError };

export function UploadPanel() {
  const [state, setState] = useState<State>({ kind: "idle" });
  const navigate = useNavigate();
  const isUploading = state.kind === "uploading";

  async function upload(file: File) {
    setState({ kind: "uploading", file });
    try {
      const report = await uploadFile(file);
      setState({ kind: "idle" });
      await navigate(`/imports/${String(report.id)}`);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setState({ kind: "error", file, error });
    }
  }

  function chooseFile(event: ChangeEvent<HTMLInputElement>) {
    const input = event.currentTarget;
    const file = input.files?.[0];
    if (file) void upload(file);
    // Without this, choosing the same file again would do nothing.
    input.value = "";
  }

  return (
    <div className="mb-6 space-y-3">
      <label
        className={`inline-flex min-h-11 items-center rounded px-5 font-medium text-white focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-blue-700 ${
          isUploading ? "bg-slate-500" : "cursor-pointer bg-blue-700"
        }`}
      >
        {isUploading ? "Uploading…" : "Upload CSV"}
        <input
          type="file"
          accept=".csv,text/csv"
          className="sr-only"
          disabled={isUploading}
          onChange={chooseFile}
        />
      </label>
      {isUploading && (
        <p role="status" className="break-words">
          Uploading {state.file.name} and checking every row…
        </p>
      )}
      {state.kind === "error" && (
        <ErrorBox error={state.error} onRetry={() => void upload(state.file)}>
          {state.error.canRetry && (
            <p className="mt-2">
              It is safe to send the same file again. Rows we already have are
              skipped.
            </p>
          )}
        </ErrorBox>
      )}
    </div>
  );
}
