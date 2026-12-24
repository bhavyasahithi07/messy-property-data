import { type SyntheticEvent, useState } from "react";
import { useSearchParams } from "react-router";
import { plainButton, textInput } from "../styles";
import { HouseResults } from "./HouseResults";

export function HousesPage() {
  // In the address, so a refresh or a shared link keeps it.
  const [params, setParams] = useSearchParams();
  const search = params.get("search") ?? "";
  const [typed, setTyped] = useState(search);

  function change(name: string, value: string) {
    const next = new URLSearchParams(params);
    if (value) next.set(name, value);
    else next.delete(name);
    setParams(next);
  }

  function runSearch(event: SyntheticEvent) {
    event.preventDefault();
    change("search", typed.trim());
  }

  return (
    <div className="space-y-6">
      <form onSubmit={runSearch} role="search">
        <label htmlFor="house-search" className="font-medium">
          Search by address or city
        </label>
        <div className="mt-1 flex gap-2">
          <input
            id="house-search"
            type="search"
            value={typed}
            maxLength={200}
            onChange={(event) => {
              setTyped(event.target.value);
            }}
            className={textInput}
          />
          <button type="submit" className={`${plainButton} shrink-0`}>
            Search
          </button>
        </div>
      </form>
      <HouseResults query={params.toString()} />
    </div>
  );
}
