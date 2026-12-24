import type { ImportReport } from "../api/imports";
import { capitalize, columnName, formatNumber, ruleName } from "../words";
import { Section } from "./Section";

type Fix = ImportReport["fixes"][number];

function total(fixes: Fix[]): number {
  return fixes.reduce((sum, fix) => sum + fix.count, 0);
}

function describe(fixes: Fix[]): string {
  const parts = fixes
    .toSorted((a, b) => b.count - a.count)
    .map((fix) => `${columnName(fix.column)} ${formatNumber(fix.count)}`);
  return capitalize(parts.join(", "));
}

export function FixList({ fixes }: { fixes: Fix[] }) {
  const byRule = [...new Set(fixes.map((fix) => fix.rule))]
    .map((rule) => ({ rule, fixes: fixes.filter((fix) => fix.rule === rule) }))
    .toSorted((a, b) => total(b.fixes) - total(a.fixes));
  return (
    <Section title="What was fixed">
      <ul className="space-y-3">
        {byRule.map((group) => (
          <li key={group.rule} className="grid grid-cols-[3.5rem_1fr]">
            <span className="font-semibold">
              {formatNumber(total(group.fixes))}
            </span>
            <span>{ruleName(group.rule)}</span>
            <span className="col-start-2 text-sm text-slate-600">
              {describe(group.fixes)}
            </span>
          </li>
        ))}
      </ul>
    </Section>
  );
}
