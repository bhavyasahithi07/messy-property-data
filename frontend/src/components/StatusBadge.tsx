import { statusName } from "../words";

const COLORS: Record<string, string> = {
  complete: "bg-green-100 text-green-900",
  "has gaps": "bg-slate-200 text-slate-900",
  "waiting for review": "bg-amber-100 text-amber-950",
  rejected: "bg-red-100 text-red-900",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={`inline-block rounded px-2 py-0.5 text-sm ${COLORS[status] ?? "bg-slate-200"}`}
    >
      {statusName(status)}
    </span>
  );
}
