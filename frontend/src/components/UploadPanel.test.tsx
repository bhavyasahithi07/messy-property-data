import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import { never, openApp, stubApi } from "../test/app";
import { firstReport, listOf, repeatReport } from "../test/reports";

const csv = new File(["address,city"], "messy-properties.csv");

function choose(file: File) {
  fireEvent.change(screen.getByLabelText(/Upload/), {
    target: { files: [file] },
  });
}

const empty = () => Response.json(listOf());
const busy = {
  code: "import_busy",
  message: "Another file is still being imported. Wait a minute and try again.",
  request_id: "busy1",
};

test("shows that it is uploading and blocks a second click", async () => {
  stubApi({ "GET /api/imports": [empty], "POST /api/imports": [never] });
  openApp();
  await screen.findByText("No data yet");
  choose(csv);
  await screen.findByText(
    "Uploading messy-properties.csv and checking every row…",
  );
  const input = screen.getByLabelText<HTMLInputElement>("Uploading…");
  expect(input.disabled).toBe(true);
});

test("opens the new report when the upload is done", async () => {
  const fetchMock = stubApi({
    "GET /api/imports": [empty, () => Response.json(listOf(firstReport))],
    "POST /api/imports": [() => Response.json(firstReport, { status: 201 })],
    "GET /api/imports/1": [() => Response.json(firstReport)],
  });
  openApp();
  await screen.findByText("No data yet");
  choose(csv);
  await screen.findByRole("heading", { name: "messy-properties.csv" });
  screen.getByLabelText("Upload CSV");

  const post = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
  const body = post?.[1]?.body as FormData;
  expect((body.get("file") as File).name).toBe("messy-properties.csv");
});

test("a refused file shows its message and keeps the report", async () => {
  const message = "The list_price column is missing. Add it and upload again.";
  stubApi({
    "GET /api/imports": [() => Response.json(listOf(firstReport))],
    "GET /api/imports/1": [() => Response.json(firstReport)],
    "POST /api/imports": [
      () =>
        Response.json(
          { code: "missing_columns", message, request_id: "r1" },
          { status: 422 },
        ),
    ],
  });
  openApp();
  await screen.findByRole("heading", { name: "messy-properties.csv" });
  choose(csv);
  await screen.findByText(message);
  screen.getByText("Request ID: r1");
  // Sending the same broken file again can't help.
  expect(screen.queryByRole("button", { name: "Try again" })).toBeNull();
  screen.getByRole("heading", { name: "messy-properties.csv" });
});

test("a busy app can be tried again with the same file", async () => {
  const fetchMock = stubApi({
    "GET /api/imports": [empty, () => Response.json(listOf(firstReport))],
    "POST /api/imports": [
      () => Response.json(busy, { status: 503 }),
      () => Response.json(firstReport, { status: 201 }),
    ],
    "GET /api/imports/1": [() => Response.json(firstReport)],
  });
  openApp();
  await screen.findByText("No data yet");
  choose(csv);
  await screen.findByText(busy.message);
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  await screen.findByRole("heading", { name: "messy-properties.csv" });
  expect(screen.queryByText(busy.message)).toBeNull();
  const posts = fetchMock.mock.calls.filter(([, i]) => i?.method === "POST");
  expect(posts).toHaveLength(2);
});

test("a lost connection says that trying again is safe", async () => {
  stubApi({
    "GET /api/imports": [empty],
    "POST /api/imports": [
      () => Promise.reject(new TypeError("Failed to fetch")),
    ],
  });
  openApp();
  await screen.findByText("No data yet");
  choose(csv);
  await screen.findByText(/can't be reached/);
  screen.getByText(/It is safe to send the same file again/);
});

test.each([
  [
    new File(["x"], "houses.xlsx"),
    "houses.xlsx is not a CSV file. In Excel, choose Save As, then CSV UTF-8, and upload that file.",
  ],
  [
    new File([new Uint8Array(5 * 1024 * 1024 + 1)], "large.csv"),
    "The file is over the 5 MB limit. Split it into smaller files and upload each one.",
  ],
])("a wrong file is refused before it is sent", async (file, message) => {
  const fetchMock = stubApi({ "GET /api/imports": [empty] });
  openApp();
  await screen.findByText("No data yet");
  choose(file);
  await screen.findByText(message);
  expect(
    fetchMock.mock.calls.every(([, init]) => init?.method !== "POST"),
  ).toBe(true);
});

test("the same file can be uploaded again", async () => {
  stubApi({
    "GET /api/imports": [
      () => Response.json(listOf(firstReport)),
      () => Response.json(listOf(repeatReport, firstReport)),
    ],
    "GET /api/imports/1": [() => Response.json(firstReport)],
    "POST /api/imports": [() => Response.json(repeatReport, { status: 201 })],
    "GET /api/imports/2": [() => Response.json(repeatReport)],
  });
  openApp();
  await screen.findByRole("heading", { name: "messy-properties.csv" });
  choose(csv);
  await screen.findByText("0 new, 187 already known. Nothing was added.");
  await waitFor(() => {
    expect(screen.getByLabelText<HTMLInputElement>("Upload CSV").value).toBe(
      "",
    );
  });
});
