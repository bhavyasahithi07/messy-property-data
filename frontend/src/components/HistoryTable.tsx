import type { HistoryEntry } from "../api/houses";
import { capitalize, columnName, valueOrBlank } from "../words";
import { DataTable } from "./DataTable";
import { ImportTime } from "./ImportTime";

type Props = { title: string; entries: HistoryEntry[] };

export function HistoryTable({ title, entries }: Props) {
  return (
    <DataTable
      title={title}
      columns={["What", "From", "To", "Who", "Why", "When"]}
      rows={entries.map((entry, index) => ({
        key: index,
        cells: [
          capitalize(columnName(entry.field)),
          valueOrBlank(entry.field, entry.from_value),
          valueOrBlank(entry.field, entry.to_value),
          entry.is_person ? entry.who : `App: ${entry.who}`,
          entry.reason,
          <ImportTime key="time" moment={entry.changed_at} />,
        ],
      }))}
    />
  );
}
