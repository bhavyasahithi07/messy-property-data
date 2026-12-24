import { fireEvent, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { openApp, stubApi } from "../test/app";
import { firstReport, listOf } from "../test/reports";

const stubReport = () => ({
  "GET /api/imports": [
    () => Response.json(listOf(firstReport)),
    () => Response.json(listOf()),
  ],
  "GET /api/imports/1": [() => Response.json(firstReport)],
});

function deleteButton() {
  return screen.getByRole<HTMLButtonElement>("button", {
    name: "Delete everything",
  });
}

function type(word: string) {
  fireEvent.change(screen.getByLabelText("Type CLEAR to confirm"), {
    target: { value: word },
  });
}

test.each(["/", "/imports/1"])(
  "clearing from %s asks first, then shows the empty page",
  async (address) => {
    const fetchMock = stubApi({
      ...stubReport(),
      "POST /api/clear": [() => Response.json({ houses_deleted: 120 })],
    });
    openApp(address);
    fireEvent.click(
      await screen.findByRole("button", { name: "Clear demo data" }),
    );
    screen.getByText("Are you sure?");
    expect(deleteButton().disabled).toBe(true);
    type("clear");
    expect(deleteButton().disabled).toBe(true);
    type("CLEAR");
    fireEvent.click(deleteButton());
    await screen.findByRole("heading", { name: "No data yet" });
    const post = fetchMock.mock.calls.find(([, i]) => i?.method === "POST");
    expect(post?.[1]?.body).toBe('{"confirm":"CLEAR"}');
  },
);

test("cancel deletes nothing", async () => {
  const fetchMock = stubApi(stubReport());
  openApp();
  fireEvent.click(
    await screen.findByRole("button", { name: "Clear demo data" }),
  );
  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
  expect(screen.queryByText("Are you sure?")).toBeNull();
  expect(fetchMock.mock.calls.some(([, i]) => i?.method === "POST")).toBe(
    false,
  );
});

test("a failed clear shows the message and keeps the report", async () => {
  const message = "Another file is still being imported.";
  stubApi({
    ...stubReport(),
    "POST /api/clear": [
      () =>
        Response.json(
          { code: "import_busy", message, request_id: "r1" },
          { status: 503 },
        ),
    ],
  });
  openApp();
  fireEvent.click(
    await screen.findByRole("button", { name: "Clear demo data" }),
  );
  type("CLEAR");
  fireEvent.click(deleteButton());
  await screen.findByText(message);
  screen.getByRole("heading", { name: "messy-properties.csv" });
});
