export function LoadingBox({ what }: { what: string }) {
  return (
    <p role="status" className="rounded border border-slate-300 p-4">
      Loading {what}… The first visit can take a minute, while the app wakes up.
    </p>
  );
}
