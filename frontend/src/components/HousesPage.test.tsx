import { fireEvent, screen, within } from "@testing-library/react";
import { expect, test } from "vitest";
import { openApp, stubApi } from "../test/app";
import { house, houseList } from "../test/houses";

const down = () =>
  Response.json(
    {
      code: "database_unavailable",
      message: "The app can't reach its database.",
      request_id: "r1",
    },
    { status: 503 },
  );

test("lists houses with their values and status", async () => {
  stubApi({ "GET /api/houses": [() => Response.json(houseList)] });
  openApp("/houses");
  screen.getByRole("status");
  const table = await screen.findByRole("table", { name: "120 houses" });
  const rows = within(table).getAllByRole("row");
  expect(rows[1]?.textContent).toBe(
    "7562 Magnolia Blvd, Atlanta, GANeeds reviewblank1,45351.5",
  );
  expect(rows[2]?.textContent).toBe(
    "2881 Sycamore St, Atlanta, GAComplete$271,0002,16932.5",
  );
  screen.getByText("Showing the first 2.");
});

test("says when there are no houses", async () => {
  stubApi({
    "GET /api/houses": [
      () =>
        Response.json({
          total: 0,
          houses: [],
          export: { ready: 0, left_out: 0 },
        }),
    ],
  });
  openApp("/houses");
  await screen.findByText(/No houses yet/);
});

test("searches by address or city, and keeps the search in the address", async () => {
  stubApi({
    "GET /api/houses": [() => Response.json(houseList)],
    "GET /api/houses?search=atlanta+oak": [
      () => Response.json({ ...houseList, total: 2 }),
    ],
  });
  openApp("/houses");
  await screen.findByRole("table", { name: "120 houses" });
  fireEvent.change(screen.getByLabelText("Search by address or city"), {
    target: { value: " atlanta oak " },
  });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));
  await screen.findByRole("table", { name: "2 houses" });
  expect(screen.queryByText(/Showing the first/)).toBeNull();
});

test("filters by status, together with the search", async () => {
  stubApi({
    "GET /api/houses?search=oak": [() => Response.json(houseList)],
    "GET /api/houses?search=oak&status=needs+review": [
      () => Response.json({ ...houseList, total: 2 }),
    ],
  });
  openApp("/houses?search=oak");
  await screen.findByRole("table", { name: "120 houses" });
  const filter = screen.getByLabelText<HTMLSelectElement>("Show");
  expect([...filter.options].map((option) => option.text)).toEqual([
    "All houses",
    "Complete",
    "Has gaps",
    "Needs review",
    "Rejected",
  ]);
  fireEvent.change(filter, { target: { value: "needs review" } });
  await screen.findByRole("table", { name: "2 houses" });
  // All houses are one choice away again.
  fireEvent.change(filter, { target: { value: "" } });
  await screen.findByRole("table", { name: "120 houses" });
});

test("a search survives a refresh, and says when nothing matches", async () => {
  stubApi({
    "GET /api/houses?search=nowhere": [
      () => Response.json({ ...houseList, total: 0, houses: [] }),
    ],
  });
  openApp("/houses?search=nowhere");
  await screen.findByText(
    "No houses match. Try other words or another filter.",
  );
  const input = screen.getByLabelText<HTMLInputElement>(
    "Search by address or city",
  );
  expect(input.value).toBe("nowhere");
});

test("an error in the list can be tried again", async () => {
  stubApi({ "GET /api/houses": [down, () => Response.json(houseList)] });
  openApp("/houses");
  await screen.findByText("The app can't reach its database.");
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  await screen.findByRole("table", { name: "120 houses" });
});

test("a house shows its values, and its history with who and why", async () => {
  stubApi({
    "GET /api/houses": [() => Response.json(houseList)],
    "GET /api/houses/28": [() => Response.json(house)],
  });
  openApp("/houses");
  fireEvent.click(
    await screen.findByRole("link", {
      name: "7562 Magnolia Blvd, Atlanta, GA",
    }),
  );
  await screen.findByRole("heading", { name: house.address });
  screen.getByText("Has gaps");
  const values = screen.getByRole("region", { name: "Current values" });
  expect(values.textContent).toContain("Price$106,000");
  expect(values.textContent).toContain("ZIPmissing");
  expect(values.textContent).toContain("Listing statusPending");

  const table = screen.getByRole("table", { name: "What changed" });
  const rows = within(table).getAllByRole("row");
  expect(rows[1]?.textContent).toContain(
    "Price$103,000$106,000SamApproved the value from R0032",
  );
  expect(rows[2]?.textContent).toContain(
    "Sqftblank1,453App: filled from another rowTaken from R0170",
  );
  // The format fixes come after, in their own group.
  screen.getByText("1 format fix");
  screen.getByRole("table", { name: "Format fixes" });
});

test("a removed space is made visible", async () => {
  const [fix] = house.format_fixes;
  const spaced = { ...fix, from_value: "Atlanta ", to_value: "Atlanta" };
  stubApi({
    "GET /api/houses/28": [
      () => Response.json({ ...house, format_fixes: [spaced] }),
    ],
  });
  openApp("/houses/28");
  const table = await screen.findByRole("table", { name: "Format fixes" });
  expect(table.textContent).toContain('"Atlanta "Atlanta');
});

test("a house with an open question links to the review", async () => {
  stubApi({
    "GET /api/houses/28": [
      () =>
        Response.json({
          ...house,
          open_questions: 1,
          history: [],
          format_fixes: [],
        }),
    ],
  });
  openApp("/houses/28");
  await screen.findByRole("link", { name: "1 open question" });
  screen.getByText("Nothing was changed. The file already had these values.");
});

test("a missing house links back to the list", async () => {
  const message = "This house doesn't exist. It may have been cleared.";
  stubApi({
    "GET /api/houses/9": [
      () =>
        Response.json(
          { code: "house_not_found", message, request_id: "r1" },
          { status: 404 },
        ),
    ],
  });
  openApp("/houses/9");
  await screen.findByText(message);
  screen.getByRole("link", { name: "All houses" });
});
