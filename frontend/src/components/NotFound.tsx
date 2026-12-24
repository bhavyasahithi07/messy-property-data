import { LatestReportLink } from "./LatestReportLink";

export function NotFound() {
  return (
    <section>
      <h2 className="text-xl font-semibold">Page not found</h2>
      <p className="mt-2">There is nothing at this address.</p>
      <LatestReportLink />
    </section>
  );
}
