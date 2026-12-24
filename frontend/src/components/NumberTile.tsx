import { formatNumber } from "../words";

type Props = {
  value: number;
  label: string;
  detail?: string;
  needsAttention?: boolean;
};

export function NumberTile({ value, label, detail, needsAttention }: Props) {
  return (
    <div
      role="group"
      aria-label={label}
      className={`rounded border p-3 sm:p-4 ${
        needsAttention
          ? "border-amber-600 bg-amber-50"
          : "border-slate-300 bg-white"
      }`}
    >
      <p className="text-3xl font-semibold">{formatNumber(value)}</p>
      <p className="mt-1">{label}</p>
      {detail && <p className="mt-1 text-sm text-slate-600">{detail}</p>}
    </div>
  );
}
