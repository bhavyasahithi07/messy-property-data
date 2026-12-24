import { type SyntheticEvent, useState } from "react";
import { plainButton, textInput } from "../styles";

type Props = { name: string; onSave: (name: string) => void };

export function ReviewerName({ name, onSave }: Props) {
  const [isEditing, setIsEditing] = useState(name === "");
  const [typed, setTyped] = useState(name);

  function save(event: SyntheticEvent) {
    event.preventDefault();
    if (!typed.trim()) return;
    onSave(typed.trim());
    setIsEditing(false);
  }

  if (!isEditing) {
    return (
      <p>
        Answering as {name}.{" "}
        <button
          type="button"
          className="py-2 text-blue-700 underline"
          onClick={() => {
            setIsEditing(true);
          }}
        >
          Change name
        </button>
      </p>
    );
  }

  return (
    <form
      onSubmit={save}
      className="rounded border border-blue-600 bg-blue-50 p-4"
    >
      <label htmlFor="reviewer-name" className="font-medium">
        Your name
      </label>
      <p className="text-sm text-slate-700">
        The history shows who decided. It is asked once in this browser.
      </p>
      <div className="mt-2 flex gap-2">
        <input
          id="reviewer-name"
          value={typed}
          maxLength={100}
          autoComplete="name"
          onChange={(event) => {
            setTyped(event.target.value);
          }}
          className={textInput}
        />
        <button type="submit" className={`${plainButton} shrink-0`}>
          Save name
        </button>
      </div>
    </form>
  );
}
