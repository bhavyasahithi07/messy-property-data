import { type ReactNode, useId, useState } from "react";
import type { OpenQuestion } from "../api/reviews";
import { dangerButton, mainButton, plainButton, textInput } from "../styles";
import { capitalize, columnName, formatValue } from "../words";
import type { SendAnswer } from "./QuestionCard";

type Props = {
  review: OpenQuestion;
  isOff: boolean;
  send: SendAnswer;
  reasonField: ReactNode;
};

export function ValueChoices({ review, isOff, send, reasonField }: Props) {
  const id = useId();
  const field = review.field ?? "";
  // By position, because several rows can have the same value.
  const [position, setPosition] = useState(() =>
    review.options.findIndex(
      (option) =>
        option.value !== null && option.value === review.suggested_value,
    ),
  );
  const chosen = review.options[position]?.value ?? null;
  const [typed, setTyped] = useState("");

  return (
    <>
      <fieldset>
        <legend className="font-medium">{capitalize(columnName(field))}</legend>
        <ul className="mt-2 divide-y divide-slate-200 border-y border-slate-200">
          {review.options.map((option, index) => (
            <li key={`${option.name} ${String(index)}`}>
              <label className="flex min-h-11 items-center gap-3 py-2">
                {option.value !== null && (
                  <input
                    type="radio"
                    name={id}
                    className="size-5 shrink-0"
                    checked={position === index}
                    onChange={() => {
                      setPosition(index);
                    }}
                  />
                )}
                <span className="min-w-0 break-words">
                  <span className="font-semibold">
                    {option.value === null
                      ? option.original || "blank"
                      : formatValue(field, option.value)}
                  </span>{" "}
                  {option.value !== null &&
                    option.value === review.suggested_value && (
                      <span className="rounded bg-blue-100 px-2 py-0.5 text-sm text-blue-900">
                        Suggested
                      </span>
                    )}{" "}
                  <span className="block text-sm text-slate-600">
                    {option.source ?? "No source given"}, {option.name}
                    {option.value !== null &&
                      option.reason &&
                      `. ${option.reason}`}
                  </span>
                </span>
              </label>
            </li>
          ))}
        </ul>
        {review.suggestion_reason && (
          <p className="mt-2 text-sm text-slate-700">
            Why it is suggested: {review.suggestion_reason}.
          </p>
        )}
      </fieldset>
      <div>
        <label htmlFor={`${id}-typed`} className="font-medium">
          Or type the right {columnName(field)}
        </label>
        <div className="mt-1 flex gap-2">
          <input
            id={`${id}-typed`}
            value={typed}
            maxLength={50}
            onChange={(event) => {
              setTyped(event.target.value);
            }}
            className={textInput}
          />
          <button
            type="button"
            disabled={isOff || !typed.trim()}
            onClick={() => {
              send({ decision: "edit", value: typed.trim() });
            }}
            className={`${plainButton} shrink-0`}
          >
            Save this value
          </button>
        </div>
      </div>
      {reasonField}
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          disabled={isOff || chosen === null}
          onClick={() => {
            if (chosen !== null) send({ decision: "approve", value: chosen });
          }}
          className={mainButton}
        >
          {chosen === null
            ? "Approve"
            : `Approve ${formatValue(field, chosen)}`}
        </button>
        <button
          type="button"
          disabled={isOff}
          onClick={() => {
            send({ decision: "reject" });
          }}
          className={dangerButton}
        >
          Reject house
        </button>
      </div>
    </>
  );
}
