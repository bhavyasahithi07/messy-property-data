import { Link } from "react-router";
import { getHouses } from "../api/houses";
import { useLoad } from "../useLoad";
import { counted, formatNumber, valueOrBlank } from "../words";
import { DataTable } from "./DataTable";
import { ErrorBox } from "./ErrorBox";
import { ExportPanel } from "./ExportPanel";
import { LoadingBox } from "./LoadingBox";
import { StatusBadge } from "./StatusBadge";

export function HouseResults({ query }: { query: string }) {
  const { state, retry } = useLoad(query, (signal) => getHouses(query, signal));

  if (state.kind === "loading") return <LoadingBox what="the houses" />;
  if (state.kind === "error") {
    return <ErrorBox error={state.error} onRetry={retry} />;
  }

  const { total, houses } = state.data;
  if (total === 0) {
    return query ? (
      <p>No houses match. Try other words or another filter.</p>
    ) : (
      <p>No houses yet. Upload a CSV on the report page first.</p>
    );
  }
  return (
    <div className="space-y-6">
      <ExportPanel counts={state.data.export} />
      <DataTable
        title={counted(total, "house", "houses")}
        columns={["Address", "Status", "Price", "Sqft", "Beds", "Baths"]}
        rows={houses.map((house) => ({
          key: house.id,
          cells: [
            <Link
              key="link"
              to={`/houses/${String(house.id)}`}
              className="text-blue-700 underline"
            >
              {house.address}
            </Link>,
            <StatusBadge key="status" status={house.status} />,
            valueOrBlank("list_price", house.list_price),
            valueOrBlank("sqft", house.sqft),
            valueOrBlank("beds", house.beds),
            valueOrBlank("baths", house.baths),
          ],
        }))}
      />
      {houses.length < total && (
        <p className="text-slate-600">
          {`Showing the first ${formatNumber(houses.length)}.`}
        </p>
      )}
    </div>
  );
}
