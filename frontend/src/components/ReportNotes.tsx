import type { ImportReport } from "../api/imports";
import { columnName, counted } from "../words";
import { Section } from "./Section";

function findNotes(report: ImportReport): string[] {
  const { rows } = report;
  const notes: [number, string][] = [
    [
      rows.waiting,
      `${counted(rows.waiting, "row", "rows")} may belong to a different house. ${rows.waiting === 1 ? "It waits" : "They wait"} until someone decides.`,
    ],
    [
      report.differs_from_saved,
      `${counted(report.differs_from_saved, "new value differs", "new values differ")} from saved ones. The saved values stay.`,
    ],
    [
      report.skipped_columns.length,
      `Columns we don't use were skipped: ${report.skipped_columns.join(", ")}.`,
    ],
    [
      report.missing_columns.length,
      `Missing columns were left blank: ${report.missing_columns.map(columnName).join(", ")}.`,
    ],
    [
      report.future_dates,
      `${counted(report.future_dates, "listed date is after the import day, so it was", "listed dates are after the import day, so they were")} left blank.`,
    ],
    [
      report.unrecognised_cities,
      `${counted(report.unrecognised_cities, "row has", "rows have")} a city that isn't on our spelling list. It was kept as it is.`,
    ],
    [
      rows.blank,
      `${counted(rows.blank, "blank row was", "blank rows were")} skipped.`,
    ],
  ];
  return notes.filter(([count]) => count > 0).map(([, note]) => note);
}

export function ReportNotes({ report }: { report: ImportReport }) {
  const notes = findNotes(report);
  if (notes.length === 0) return null;
  return (
    <Section title="Good to know">
      <ul className="list-disc space-y-2 pl-5 break-words">
        {notes.map((note) => (
          <li key={note}>{note}</li>
        ))}
      </ul>
    </Section>
  );
}
