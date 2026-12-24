import { Link, useParams } from "react-router";
import { getHouse, type House } from "../api/houses";
import { useLoad } from "../useLoad";
import { capitalize, columnName, counted, formatValue } from "../words";
import { ErrorBox } from "./ErrorBox";
import { HistoryTable } from "./HistoryTable";
import { LoadingBox } from "./LoadingBox";
import { Section } from "./Section";
import { StatusBadge } from "./StatusBadge";

function showValue(house: House, field: string, value: string | null): string {
  if (value !== null) return formatValue(field, value);
  return house.missing_fields.includes(field)
    ? "missing"
    : "waiting for an answer";
}

export function HousePage() {
  const { houseId = "" } = useParams();
  const { state, retry } = useLoad(houseId, (signal) =>
    getHouse(houseId, signal),
  );
  const back = (
    <Link to="/houses" className="inline-block py-2 text-blue-700 underline">
      All houses
    </Link>
  );

  if (state.kind === "loading") return <LoadingBox what="the house" />;
  if (state.kind === "error") {
    return (
      <ErrorBox error={state.error} onRetry={retry}>
        {back}
      </ErrorBox>
    );
  }

  const house = state.data;
  return (
    <div className="space-y-8">
      <header>
        {back}
        <h2 className="mb-2 text-xl font-semibold break-words">
          {house.address}
        </h2>
        <StatusBadge status={house.status} />
        {house.open_questions > 0 && (
          <Link to="/review" className="ml-3 text-blue-700 underline">
            {counted(house.open_questions, "open question", "open questions")}
          </Link>
        )}
      </header>
      <Section title="Current values">
        <dl className="grid gap-x-8 sm:grid-cols-2">
          {house.values.map(({ field, value }) => (
            <div
              key={field}
              className="flex justify-between gap-4 border-b border-slate-200 py-2"
            >
              <dt className="text-slate-600">
                {capitalize(columnName(field))}
              </dt>
              <dd
                className={`text-right ${value === null ? "text-slate-600 italic" : "font-medium"}`}
              >
                {showValue(house, field, value)}
              </dd>
            </div>
          ))}
        </dl>
      </Section>
      {house.history.length > 0 && (
        <HistoryTable title="What changed" entries={house.history} />
      )}
      {house.format_fixes.length > 0 && (
        <details>
          <summary className="min-h-11 cursor-pointer py-2 font-medium">
            {counted(house.format_fixes.length, "format fix", "format fixes")}
          </summary>
          <div className="mt-3">
            <HistoryTable title="Format fixes" entries={house.format_fixes} />
          </div>
        </details>
      )}
      {house.history.length + house.format_fixes.length === 0 && (
        <p>Nothing was changed. The file already had these values.</p>
      )}
    </div>
  );
}
