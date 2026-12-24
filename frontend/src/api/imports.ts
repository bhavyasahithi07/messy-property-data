import { z } from "zod";
import { ApiError, getJson, postFile } from "./client";

const count = z.number().int();

const reportSchema = z.object({
  id: count,
  file_name: z.string(),
  imported_at: z.iso.datetime({ offset: true }),
  rows: z.object({
    arrived: count,
    new: count,
    known: count,
    merged: count,
    waiting: count,
    rejected: count,
    blank: count,
  }),
  houses: z.object({
    added: count,
    complete: count,
    has_gaps: count,
    waiting_for_review: count,
  }),
  need_you: z.object({ total: count, from_this_file: count }),
  fixed_total: count,
  fixes: z.array(z.object({ rule: z.string(), column: z.string(), count })),
  problems: z.array(
    z.object({
      field: z.string(),
      before: count,
      after: count,
      conflicts: count,
    }),
  ),
  // The percent is null when there were no new rows to judge.
  clean_on_arrival: z.object({
    clean: count,
    rows: count,
    percent: count.nullable(),
  }),
  clean_by_source: z.array(
    z.object({
      source: z.string(),
      clean: count,
      rows: count,
      percent: count.nullable(),
    }),
  ),
  rejected_rows: z.array(
    z.object({ row_number: count, name: z.string(), reason: z.string() }),
  ),
  differs_from_saved: count,
  future_dates: count,
  unrecognised_cities: count,
  skipped_columns: z.array(z.string()),
  missing_columns: z.array(z.string()),
});

const listSchema = z.object({
  total: count,
  imports: z.array(
    z.object({
      id: count,
      file_name: z.string(),
      imported_at: z.iso.datetime({ offset: true }),
      rows_arrived: count,
      rows_new: count,
      rows_known: count,
      rows_rejected: count,
      houses_added: count,
    }),
  ),
});

export type ImportReport = z.infer<typeof reportSchema>;
export type ImportList = z.infer<typeof listSchema>;

const MAX_FILE_MB = 5;

export function getImports(signal: AbortSignal): Promise<ImportList> {
  return getJson("/api/imports", listSchema, signal);
}

export function getReport(
  id: string,
  signal: AbortSignal,
): Promise<ImportReport> {
  return getJson(
    `/api/imports/${encodeURIComponent(id)}`,
    reportSchema,
    signal,
  );
}

export async function uploadFile(file: File): Promise<ImportReport> {
  const problem = findProblem(file);
  if (problem) throw new ApiError(problem, null, false);
  return postFile("/api/imports", reportSchema, file);
}

/** The API checks this too. Here it saves sending a file that can't work. */
function findProblem(file: File): string | null {
  if (!file.name.toLowerCase().endsWith(".csv")) {
    return `${file.name} is not a CSV file. In Excel, choose Save As, then CSV UTF-8, and upload that file.`;
  }
  if (file.size > MAX_FILE_MB * 1024 * 1024) {
    return `The file is over the ${String(MAX_FILE_MB)} MB limit. Split it into smaller files and upload each one.`;
  }
  return null;
}
