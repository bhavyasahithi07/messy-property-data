import type { ImportList, ImportReport } from "../api/imports";

/** The live site's real answer for the messy file. */
export const firstReport: ImportReport = {
  id: 1,
  file_name: "messy-properties.csv",
  imported_at: "2026-12-24T00:05:16.705028Z",
  rows: {
    arrived: 187,
    new: 187,
    known: 0,
    merged: 67,
    waiting: 0,
    rejected: 0,
    blank: 0,
  },
  houses: { added: 120, complete: 68, has_gaps: 37, waiting_for_review: 15 },
  need_you: { total: 15, from_this_file: 15 },
  fixed_total: 441,
  fixes: [
    { rule: "format", column: "listed_date", count: 94 },
    { rule: "format", column: "source", count: 156 },
    { rule: "city spelling", column: "city", count: 7 },
  ],
  problems: [
    { field: "list_price", before: 10, after: 5, conflicts: 3 },
    { field: "zip", before: 27, after: 20, conflicts: 0 },
  ],
  clean_on_arrival: { clean: 106, rows: 187, percent: 57 },
  clean_by_source: [
    { source: "Partner Feed", clean: 21, rows: 31, percent: 68 },
    { source: "Legacy", clean: 18, rows: 39, percent: 46 },
  ],
  rejected_rows: [],
  differs_from_saved: 0,
  future_dates: 3,
  unrecognised_cities: 0,
  skipped_columns: [],
  missing_columns: [],
};

export const repeatReport: ImportReport = {
  ...firstReport,
  id: 2,
  imported_at: "2026-12-24T00:05:18.851608Z",
  rows: { ...firstReport.rows, new: 0, known: 187, merged: 0 },
  houses: { added: 0, complete: 0, has_gaps: 0, waiting_for_review: 0 },
  need_you: { total: 15, from_this_file: 0 },
  fixed_total: 0,
  fixes: [],
  problems: [{ field: "list_price", before: 0, after: 0, conflicts: 0 }],
  clean_on_arrival: { clean: 0, rows: 0, percent: null },
  clean_by_source: [],
  future_dates: 0,
};

export function listOf(...reports: ImportReport[]): ImportList {
  return {
    total: reports.length,
    imports: reports.map((report) => ({
      id: report.id,
      file_name: report.file_name,
      imported_at: report.imported_at,
      rows_arrived: report.rows.arrived,
      rows_new: report.rows.new,
      rows_known: report.rows.known,
      rows_rejected: report.rows.rejected,
      houses_added: report.houses.added,
    })),
  };
}
