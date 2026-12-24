import type { ImportReport } from "../api/imports";
import { capitalize, columnName, counted, formatNumber } from "../words";
import { CleanOnArrival } from "./CleanOnArrival";
import { DataTable } from "./DataTable";
import { FixList } from "./FixList";
import { ImportTime } from "./ImportTime";
import { NumberTile } from "./NumberTile";
import { ReportNotes } from "./ReportNotes";

function describeKnown({ rows }: ImportReport): string | null {
  if (rows.known === 0) return null;
  const summary = `${formatNumber(rows.new)} new, ${formatNumber(rows.known)} already known.`;
  return rows.new === 0 ? `${summary} Nothing was added.` : summary;
}

export function ReportView({ report }: { report: ImportReport }) {
  const { rows, houses, need_you: needYou } = report;
  const known = describeKnown(report);
  const problems = report.problems.filter(
    (problem) => problem.before + problem.after + problem.conflicts > 0,
  );

  return (
    <article className="space-y-8">
      <header>
        <h2 className="text-xl font-semibold break-words">
          {report.file_name}
        </h2>
        <p className="text-slate-600">
          <ImportTime moment={report.imported_at} />
        </p>
        {known && (
          <p className="mt-3 rounded border border-blue-600 bg-blue-50 p-3 text-blue-950">
            {known}
          </p>
        )}
      </header>

      <div>
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <NumberTile
            value={rows.arrived}
            label={rows.arrived === 1 ? "row arrived" : "rows arrived"}
            detail={`${formatNumber(rows.rejected)} rejected`}
          />
          <NumberTile
            value={report.fixed_total}
            label={`${report.fixed_total === 1 ? "value" : "values"} fixed automatically`}
          />
          <NumberTile
            value={rows.merged}
            label={`${rows.merged === 1 ? "duplicate" : "duplicates"} merged`}
          />
          <NumberTile
            value={needYou.total}
            label={needYou.total === 1 ? "house needs you" : "houses need you"}
            detail={`${formatNumber(needYou.from_this_file)} from this file`}
            needsAttention={needYou.total > 0}
          />
        </div>
        {rows.new > 0 && (
          <p className="mt-3">
            {`${counted(houses.added, "new house", "new houses")}. In this file: ${formatNumber(houses.complete)} complete, ${formatNumber(houses.has_gaps)} with small gaps, ${formatNumber(houses.waiting_for_review)} waiting for review.`}
          </p>
        )}
      </div>

      <CleanOnArrival
        clean_on_arrival={report.clean_on_arrival}
        clean_by_source={report.clean_by_source}
      />
      {problems.length > 0 && (
        <DataTable
          title="Problems before and after"
          columns={[
            "Missing or impossible",
            "Before",
            "After",
            "Rows disagree",
          ]}
          rows={problems.map((problem) => ({
            key: problem.field,
            cells: [
              capitalize(columnName(problem.field)),
              counted(problem.before, "row", "rows"),
              counted(problem.after, "house", "houses"),
              counted(problem.conflicts, "house", "houses"),
            ],
          }))}
        />
      )}
      {report.fixes.length > 0 && <FixList fixes={report.fixes} />}
      {report.rejected_rows.length > 0 && (
        <DataTable
          title="Rejected rows"
          columns={["Row", "Name", "Reason"]}
          rows={report.rejected_rows.map((row) => ({
            key: row.row_number,
            cells: [String(row.row_number), row.name, row.reason],
          }))}
        />
      )}
      <ReportNotes report={report} />
    </article>
  );
}
