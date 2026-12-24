import { type ReactNode, useId, useState } from "react";
import {
  type Answer,
  answerReview,
  type Answered,
  type OpenQuestion,
} from "../api/reviews";
import { plainButton, textInput } from "../styles";
import { useSubmit } from "../useSubmit";
import { ErrorBox } from "./ErrorBox";
import { SameHouseChoices } from "./SameHouseChoices";
import { ValueChoices } from "./ValueChoices";

type Props = {
  review: OpenQuestion;
  name: string;
  onAnswered: (answered: Answered) => void;
  onRefresh: () => void;
};

export type SendAnswer = (answer: Omit<Answer, "note">) => void;

export function QuestionCard({ review, name, onAnswered, onRefresh }: Props) {
  const id = useId();
  const [note, setNote] = useState("");
  const { state, submit } = useSubmit();
  const isOff = !name || state.kind === "saving";
  const Choices = review.field ? ValueChoices : SameHouseChoices;

  const send: SendAnswer = (answer) => {
    submit(async () => {
      onAnswered(
        await answerReview(review.id, name, { ...answer, note: note.trim() }),
      );
    });
  };

  const reasonField: ReactNode = (
    <div>
      <label htmlFor={`${id}-note`} className="font-medium">
        Reason{" "}
        <span className="font-normal text-slate-600">
          {review.field
            ? "(only needed for a value outside the limits)"
            : "(optional)"}
        </span>
      </label>
      <input
        id={`${id}-note`}
        value={note}
        maxLength={500}
        onChange={(event) => {
          setNote(event.target.value);
        }}
        className={`mt-1 ${textInput}`}
      />
    </div>
  );

  return (
    <article
      aria-labelledby={id}
      className="space-y-4 rounded border border-slate-300 p-4"
    >
      <header>
        <h3 id={id} className="text-lg font-semibold break-words">
          {review.house.address}
        </h3>
        <p className="mt-1 break-words text-slate-700">{review.reason}</p>
      </header>
      <Choices
        review={review}
        isOff={isOff}
        send={send}
        reasonField={reasonField}
      />
      {state.kind === "error" && (
        <ErrorBox error={state.error} onRetry={state.retry}>
          {state.error.code === "already_answered" && (
            <button
              type="button"
              onClick={onRefresh}
              className={`mt-3 ${plainButton}`}
            >
              Show open questions
            </button>
          )}
        </ErrorBox>
      )}
    </article>
  );
}
