import { Link } from "react-router";
import type { ImportList } from "../api/imports";
import { formatNumber } from "../words";
import { DataTable } from "./DataTable";
import { ImportTime } from "./ImportTime";

type Props = { list: ImportList; shownId: number };

export function PastImports({ list, shownId }: Props) {
  return (
    <div>
      <DataTable
        title="Past imports"
        columns={["File", "Imported", "Arrived", "New", "Known", "New houses"]}
        rows={list.imports.map((item) => ({
          key: item.id,
          cells: [
            <Link
              key="link"
              to={`/imports/${String(item.id)}`}
              aria-current={item.id === shownId ? "page" : undefined}
              className="text-blue-700 underline aria-[current=page]:font-semibold"
            >
              {item.file_name}
            </Link>,
            <ImportTime key="time" moment={item.imported_at} />,
            formatNumber(item.rows_arrived),
            formatNumber(item.rows_new),
            formatNumber(item.rows_known),
            formatNumber(item.houses_added),
          ],
        }))}
      />
      {list.total > list.imports.length && (
        <p className="mt-3 text-slate-600">
          {`Showing the latest ${formatNumber(list.imports.length)} of ${formatNumber(list.total)}.`}
        </p>
      )}
    </div>
  );
}
