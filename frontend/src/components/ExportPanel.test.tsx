import { fireEvent, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { openApp, stubApi } from "../test/app";
import { houseList } from "../test/houses";

test("exports the ready houses and says how many are left out", async () => {
  const fetchMock = stubApi({
    "GET /api/houses": [() => Response.json(houseList)],
    "GET /api/houses/export.csv": [() => new Response("address\n")],
  });
  const createUrl = vi.fn(() => "blob:houses");
  vi.stubGlobal(
    "URL",
    Object.assign(URL, {
      createObjectURL: createUrl,
      revokeObjectURL: vi.fn(),
    }),
  );
  const click = vi
    .spyOn(HTMLAnchorElement.prototype, "click")
    .mockImplementation(() => undefined);
  openApp("/houses");
  const button = await screen.findByRole("button", {
    name: "Export 105 houses",
  });
  screen.getByText("15 left out, because they need review or were rejected.");
  fireEvent.click(button);
  await screen.findByText("Saved as clean-houses.csv.");
  expect(createUrl).toHaveBeenCalledOnce();
  expect(click).toHaveBeenCalledOnce();
  expect(fetchMock.mock.calls.at(-1)?.[0]).toBe("/api/houses/export.csv");
  click.mockRestore();
});

test("a failed export shows the message and can be tried again", async () => {
  const message = "The app can't reach its database.";
  stubApi({
    "GET /api/houses": [() => Response.json(houseList)],
    "GET /api/houses/export.csv": [
      () =>
        Response.json(
          { code: "database_unavailable", message, request_id: "r1" },
          { status: 503 },
        ),
    ],
  });
  openApp("/houses");
  fireEvent.click(
    await screen.findByRole("button", { name: "Export 105 houses" }),
  );
  await screen.findByText(message);
  screen.getByRole("button", { name: "Try again" });
});

test("there is nothing to export when no house is ready", async () => {
  stubApi({
    "GET /api/houses": [
      () =>
        Response.json({ ...houseList, export: { ready: 0, left_out: 120 } }),
    ],
  });
  openApp("/houses");
  const button = await screen.findByRole<HTMLButtonElement>("button", {
    name: "Export 0 houses",
  });
  expect(button.disabled).toBe(true);
});
