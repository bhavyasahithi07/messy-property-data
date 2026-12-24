import { useState } from "react";
import { clearData, CONFIRMATION } from "../api/clear";
import { dangerButton, plainButton, textInput } from "../styles";
import { useSubmit } from "../useSubmit";
import { ErrorBox } from "./ErrorBox";

export function ClearPanel({ onCleared }: { onCleared: () => void }) {
  const [isAsking, setIsAsking] = useState(false);
  const [typed, setTyped] = useState("");
  const { state, submit } = useSubmit();

  function close() {
    setIsAsking(false);
    setTyped("");
  }

  function clear() {
    submit(async () => {
      await clearData();
      close();
      onCleared();
    });
  }

  if (!isAsking) {
    return (
      <button
        type="button"
        onClick={() => {
          setIsAsking(true);
        }}
        className={dangerButton}
      >
        Clear demo data
      </button>
    );
  }

  return (
    <div className="space-y-3 rounded border border-red-600 bg-red-50 p-4">
      <p className="font-semibold">Are you sure?</p>
      <p>
        This deletes every import, house, question and history line, for
        everyone who uses this page. It can't be undone.
      </p>
      <label htmlFor="confirm-clear" className="block font-medium">
        Type {CONFIRMATION} to confirm
      </label>
      <input
        id="confirm-clear"
        value={typed}
        autoComplete="off"
        autoCapitalize="characters"
        onChange={(event) => {
          setTyped(event.target.value);
        }}
        className={`max-w-60 ${textInput}`}
      />
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          disabled={typed !== CONFIRMATION || state.kind === "saving"}
          onClick={clear}
          className={dangerButton}
        >
          Delete everything
        </button>
        <button type="button" onClick={close} className={plainButton}>
          Cancel
        </button>
      </div>
      {state.kind === "error" && (
        <ErrorBox error={state.error} onRetry={state.retry} />
      )}
    </div>
  );
}
