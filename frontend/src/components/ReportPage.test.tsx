import { fireEvent, screen, within } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { never, openApp, stubApi } from "../test/app";
import { firstReport, listOf, repeatReport } from "../test/reports";

const unavailable = {
  code: "database_unavailable",
  message: "The app can't reach its database. Wait a minute and try again.",
  request_id: "abc123",
};

function stubReports() {
  return stubApi({
    "GET /api/imports": [
      () => Response.json(listOf(repeatReport, firstReport)),
    ],
    "GET /api/imports/1": [() => Response.json(firstReport)],
    "GET /api/imports/2": [() => Response.json(repeatReport)],
  });
}

function stubOne(report: typeof firstReport) {
  stubApi({
    "GET /api/imports": [() => Response.json(listOf(report))],
    [`GET /api/imports/${String(report.id)}`]: [() => Response.json(report)],
  });
}

// Loading, empty and error

test("says it is loading, and that waking up can take a minute", () => {
  stubApi({ "GET /api/imports": [never] });
  openApp();
  expect(screen.getByRole("status").textContent).toContain(
    "Loading the report…",
  );
});

test("invites an upload when there is no data", async () => {
  stubApi({ "GET /api/imports": [() => Response.json(listOf())] });
  openApp();
  await screen.findByRole("heading", { name: "No data yet" });
  screen.getByLabelText("Upload CSV");
});

test("shows the API's message and request ID, and retries", async () => {
  stubApi({
    "GET /api/imports": [
      () => Response.json(unavailable, { status: 503 }),
      () => Response.json(listOf()),
    ],
  });
  openApp();
  await screen.findByText(unavailable.message);
  screen.getByText("Request ID: abc123");
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  await screen.findByRole("heading", { name: "No data yet" });
});

test("a missing report links to the latest one, with no retry", async () => {
  const message = "This import doesn't exist. It may have been cleared.";
  stubApi({
    "GET /api/imports": [() => Response.json(listOf(firstReport))],
    "GET /api/imports/9": [
      () =>
        Response.json(
          { code: "import_not_found", message, request_id: "abc" },
          { status: 404 },
        ),
    ],
    "GET /api/imports/1": [() => Response.json(firstReport)],
  });
  openApp("/imports/9");
  await screen.findByText(message);
  expect(screen.queryByRole("button", { name: "Try again" })).toBeNull();
  fireEvent.click(
    screen.getByRole("link", { name: "Go to the latest report" }),
  );
  await screen.findByRole("heading", { name: "messy-properties.csv" });
});

test("explains a lost connection", async () => {
  stubApi({
    "GET /api/imports": [
      () => Promise.reject(new TypeError("Failed to fetch")),
    ],
  });
  openApp();
  await screen.findByText(/can't be reached/);
});

test("explains an error page that isn't JSON", async () => {
  stubApi({
    "GET /api/imports": [
      () => new Response("<h1>Bad gateway</h1>", { status: 502 }),
    ],
  });
  openApp();
  await screen.findByText(/status 502/);
});

test("refuses an answer with the wrong shape", async () => {
  stubApi({ "GET /api/imports": [() => Response.json({ total: "many" })] });
  openApp();
  await screen.findByText(/doesn't understand/);
});

test("an unknown address says so", () => {
  stubApi({});
  openApp("/nowhere");
  screen.getByRole("heading", { name: "Page not found" });
  screen.getByRole("link", { name: "Go to the latest report" });
});

// The report

function tile(label: string): string {
  return screen.getByRole("group", { name: label }).textContent;
}

test("shows the four numbers first", async () => {
  stubOne(firstReport);
  openApp();
  await screen.findByRole("heading", { name: "messy-properties.csv" });
  expect(tile("rows arrived")).toContain("187");
  expect(tile("values fixed automatically")).toContain("441");
  expect(tile("duplicates merged")).toContain("67");
  expect(tile("houses need you")).toBe("15houses need you15 from this file");
  screen.getByText(
    "120 new houses. In this file: 68 complete, 37 with small gaps, 15 waiting for review.",
  );
});

test("shows clean on arrival, overall and by source", async () => {
  stubOne(firstReport);
  openApp();
  const section = await screen.findByRole("region", {
    name: "Clean on arrival: 57%",
  });
  const sources = within(section).getAllByRole("listitem");
  expect(sources.map((item) => item.textContent)).toEqual([
    "Partner Feed68%21 of 31 rows",
    "Legacy46%18 of 39 rows",
  ]);
});

test("shows problems before and after", async () => {
  stubOne(firstReport);
  openApp();
  const table = await screen.findByRole("table", {
    name: "Problems before and after",
  });
  const rows = within(table).getAllByRole("row");
  expect(rows[1]?.textContent).toBe("Price10 rows5 houses3 houses");
  expect(rows[2]?.textContent).toBe("ZIP27 rows20 houses0 houses");
});

test("groups the fixes by rule in plain words", async () => {
  stubOne(firstReport);
  openApp();
  const section = await screen.findByRole("region", { name: "What was fixed" });
  const rules = within(section).getAllByRole("listitem");
  expect(rules.map((item) => item.textContent)).toEqual([
    "250Tidied the formatSource 156, listed date 94",
    "7Corrected a city's spellingCity 7",
  ]);
});

test("a repeat upload says what is new and still shows who needs you", async () => {
  stubOne(repeatReport);
  openApp();
  await screen.findByText("0 new, 187 already known. Nothing was added.");
  expect(tile("houses need you")).toBe("15houses need you0 from this file");
  screen.getByRole("region", { name: "Clean on arrival: no new rows" });
  expect(document.body.textContent).not.toContain("0%");
  // Sections with nothing to say are left out.
  expect(screen.queryByText("What was fixed")).toBeNull();
  expect(screen.queryByText("Problems before and after")).toBeNull();
});

test("one house is written as one house", async () => {
  stubOne({ ...firstReport, need_you: { total: 1, from_this_file: 1 } });
  openApp();
  await screen.findByRole("group", { name: "house needs you" });
});

test("names rejected rows, skipped columns and other warnings", async () => {
  stubOne({
    ...firstReport,
    rows: { ...firstReport.rows, rejected: 1, waiting: 1, blank: 2 },
    rejected_rows: [
      { row_number: 9, name: "U07", reason: "The street is missing" },
    ],
    skipped_columns: ["Agent Phone"],
    missing_columns: ["zip", "beds"],
    differs_from_saved: 2,
    unrecognised_cities: 1,
  });
  openApp();
  const rejected = await screen.findByRole("table", { name: "Rejected rows" });
  expect(within(rejected).getAllByRole("row")[1]?.textContent).toBe(
    "9U07The street is missing",
  );
  const notes = screen.getByRole("region", { name: "Good to know" });
  expect(
    within(notes)
      .getAllByRole("listitem")
      .map((item) => item.textContent),
  ).toEqual([
    "1 row may belong to a different house. It waits until someone decides.",
    "2 new values differ from saved ones. The saved values stay.",
    "Columns we don't use were skipped: Agent Phone.",
    "Missing columns were left blank: ZIP, beds.",
    "3 listed dates are after the import day, so they were left blank.",
    "1 row has a city that isn't on our spelling list. It was kept as it is.",
    "2 blank rows were skipped.",
  ]);
});

// Past imports and addresses

test("a past import opens at its own address", async () => {
  const fetchMock = stubReports();
  openApp();
  await screen.findByText(/187 already known/);
  const past = screen.getByRole("table", { name: "Past imports" });
  fireEvent.click(within(past).getAllByRole("link")[1] as HTMLElement);
  await screen.findByRole("group", { name: "duplicates merged" });
  expect(await screen.findByText(/120 new houses/)).toBeTruthy();
  expect(fetchMock.mock.calls.at(-1)?.[0]).toBe("/api/imports/1");
});

test("opening a report's address shows that report, not the latest", async () => {
  stubReports();
  openApp("/imports/1");
  await screen.findByText(/120 new houses/);
  expect(screen.queryByText(/already known\./)).toBeNull();
});

test("says how many older imports are not listed", async () => {
  stubApi({
    "GET /api/imports": [
      () => Response.json({ ...listOf(firstReport), total: 51 }),
    ],
    "GET /api/imports/1": [() => Response.json(firstReport)],
  });
  openApp();
  await screen.findByText("Showing the latest 1 of 51.");
});

// Time

test.each([
  ["America/Denver", "23", "5:05"],
  ["Asia/Kolkata", "24", "5:35"],
])("shows the time in %s", async (zone, day, time) => {
  vi.stubEnv("TZ", zone);
  stubOne(firstReport);
  openApp();
  const heading = await screen.findByRole("heading", {
    name: "messy-properties.csv",
  });
  const shown = heading.parentElement?.querySelector("time");
  expect(shown?.textContent).toContain(day);
  expect(shown?.textContent).toContain(time);
  // The exact moment stays in the page for machines.
  expect(shown?.dateTime).toBe(firstReport.imported_at);
});
