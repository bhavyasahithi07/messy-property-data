import type { ReactNode } from "react";
import type { OpenQuestion } from "../api/reviews";
import { mainButton, plainButton } from "../styles";
import { capitalize, columnName, formatValue } from "../words";
import { DataTable } from "./DataTable";
import type { SendAnswer } from "./QuestionCard";

type Props = {
  review: OpenQuestion;
  isOff: boolean;
  send: SendAnswer;
  reasonField: ReactNode;
};

type Option = OpenQuestion["options"][number];

/** Two rows can share a name, so the row's own id comes first. */
function rowKey(option: Option): string {
  return `${String(option.raw_row_id)} ${option.name}`;
}

function show(option: Option | undefined): string {
  return option?.value ? formatValue(option.field, option.value) : "blank";
}

export function SameHouseChoices({ review, isOff, send, reasonField }: Props) {
  const fields = [...new Set(review.options.map((option) => option.field))];
  const rows = [
    ...new Map(review.options.map((option) => [rowKey(option), option.name])),
  ];

  return (
    <>
      <DataTable
        title="What each row says"
        columns={["Row", ...fields.map((f) => capitalize(columnName(f)))]}
        rows={rows.map(([key, name]) => ({
          key,
          cells: [
            name,
            ...fields.map((field) =>
              show(
                review.options.find(
                  (option) => rowKey(option) === key && option.field === field,
                ),
              ),
            ),
          ],
        }))}
      />
      {reasonField}
      <p className="font-medium">{review.question}</p>
      <div className="flex flex-wrap gap-2">
        {review.buildings.length === 0 ? (
          <button
            type="button"
            disabled={isOff}
            onClick={() => {
              send({ decision: "same" });
            }}
            className={mainButton}
          >
            Same house
          </button>
        ) : (
          review.buildings.map(({ number }) => (
            <button
              key={number}
              type="button"
              disabled={isOff}
              onClick={() => {
                send({ decision: "same", building: number });
              }}
              className={mainButton}
            >
              Same as building {number}
            </button>
          ))
        )}
        <button
          type="button"
          disabled={isOff}
          onClick={() => {
            send({ decision: "different" });
          }}
          className={plainButton}
        >
          Different houses
        </button>
      </div>
    </>
  );
}
