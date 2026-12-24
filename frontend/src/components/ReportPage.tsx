import { useParams } from "react-router";
import {
  getImports,
  getReport,
  type ImportList,
  type ImportReport,
} from "../api/imports";
import { useLoad } from "../useLoad";
import { ErrorBox } from "./ErrorBox";
import { LatestReportLink } from "./LatestReportLink";
import { PastImports } from "./PastImports";
import { ReportView } from "./ReportView";

type PageData = { list: ImportList; report: ImportReport | null };

async function loadPage(
  importId: string | undefined,
  signal: AbortSignal,
): Promise<PageData> {
  const list = await getImports(signal);
  const latest = list.imports[0];
  const id = importId ?? (latest && String(latest.id));
  return { list, report: id ? await getReport(id, signal) : null };
}

/** The import in the address, or the latest one. */
export function ReportPage() {
  const { importId } = useParams();
  const { state, retry } = useLoad(importId ?? "latest", (signal) =>
    loadPage(importId, signal),
  );

  if (state.kind === "loading") {
    return (
      <p role="status" className="rounded border border-slate-300 p-4">
        Loading the report… The first visit can take a minute, while the app
        wakes up.
      </p>
    );
  }

  if (state.kind === "error") {
    return (
      <ErrorBox error={state.error} onRetry={retry}>
        {importId && <LatestReportLink />}
      </ErrorBox>
    );
  }

  const { list, report } = state.data;
  if (!report) {
    return (
      <section className="rounded border border-dashed border-slate-400 p-6">
        <h2 className="text-xl font-semibold">No data yet</h2>
        <p className="mt-2">
          Upload a CSV of property listings. You will see what arrived, what was
          fixed and what needs a decision.
        </p>
      </section>
    );
  }

  return (
    <div className="space-y-8">
      <ReportView report={report} />
      <PastImports list={list} shownId={report.id} />
    </div>
  );
}
