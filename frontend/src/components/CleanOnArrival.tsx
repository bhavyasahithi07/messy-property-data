import type { ImportReport } from "../api/imports";
import { counted, formatNumber } from "../words";
import { Section } from "./Section";

type Props = Pick<ImportReport, "clean_on_arrival" | "clean_by_source">;

export function CleanOnArrival({ clean_on_arrival, clean_by_source }: Props) {
  const { percent } = clean_on_arrival;
  const result = percent === null ? "no new rows" : `${String(percent)}%`;
  return (
    <Section title={`Clean on arrival: ${result}`}>
      <p className="mb-4 text-slate-600">
        New rows that arrived with a usable price, sqft, beds, baths and ZIP.
      </p>
      <ul className="space-y-3">
        {clean_by_source.map((item) => (
          <li
            key={item.source}
            className="grid grid-cols-[1fr_auto] gap-x-3 gap-y-1 sm:grid-cols-[12rem_1fr_3rem_8rem] sm:items-center"
          >
            <span className="break-words">{item.source}</span>
            <span
              aria-hidden="true"
              className="order-last col-span-2 h-2 rounded bg-slate-200 sm:order-none sm:col-span-1"
            >
              <span
                className="block h-2 rounded bg-blue-600"
                style={{ width: `${String(item.percent ?? 0)}%` }}
              />
            </span>
            <span className="text-right font-medium">
              {String(item.percent ?? 0)}%
            </span>
            <span className="col-span-2 text-sm text-slate-600 sm:col-span-1">
              {formatNumber(item.clean)} of {counted(item.rows, "row", "rows")}
            </span>
          </li>
        ))}
      </ul>
    </Section>
  );
}
