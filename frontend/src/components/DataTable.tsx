import { type ReactNode, useId } from "react";

type Props = {
  title: string;
  columns: string[];
  rows: { key: number | string; cells: ReactNode[] }[];
};

/**
 * A table on a laptop, and one card per row on a phone. The roles are written
 * out because browsers drop them when a table isn't displayed as one.
 */
export function DataTable({ title, columns, rows }: Props) {
  const id = useId();
  return (
    <section>
      <h3 id={id} className="mb-3 text-lg font-semibold">
        {title}
      </h3>
      <table
        role="table"
        aria-labelledby={id}
        className="block w-full text-left sm:table"
      >
        <thead role="rowgroup" className="sr-only sm:not-sr-only">
          <tr role="row" className="border-b border-slate-400">
            {columns.map((column) => (
              <th
                key={column}
                role="columnheader"
                scope="col"
                className="py-2 pr-4 font-medium text-slate-600"
              >
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody role="rowgroup" className="block space-y-3 sm:table-row-group">
          {rows.map((row) => (
            <tr
              key={row.key}
              role="row"
              className="block rounded border border-slate-300 p-3 sm:table-row sm:rounded-none sm:border-0 sm:border-b sm:p-0"
            >
              {row.cells.map((cell, index) => (
                <td
                  key={columns[index]}
                  role="cell"
                  data-label={columns[index]}
                  className="flex justify-between gap-4 py-1 before:shrink-0 before:text-slate-600 before:content-[attr(data-label)] sm:table-cell sm:py-2 sm:pr-4 sm:before:content-none"
                >
                  <span className="min-w-0 text-right break-words whitespace-pre-wrap sm:text-left">
                    {cell}
                  </span>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
