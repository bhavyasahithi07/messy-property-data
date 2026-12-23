import { fireEvent, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { HealthStatus } from "./HealthStatus";

const healthy = { status: "ok", database: "connected" };
const unavailable = {
  code: "database_unavailable",
  message: "The app can't reach its database. Wait a minute and try again.",
  request_id: "abc123",
};

function stubFetch() {
  const fetchMock = vi.fn<typeof fetch>();
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

test("shows a loading message while waiting", () => {
  stubFetch().mockReturnValue(new Promise<Response>(() => undefined));
  render(<HealthStatus />);
  expect(screen.getByRole("status").textContent).toBe("Checking the database…");
});

test("shows that the database is connected", async () => {
  stubFetch().mockResolvedValue(Response.json(healthy));
  render(<HealthStatus />);
  await screen.findByText("Database: connected");
});

test("shows the API's message and request ID, and retries", async () => {
  stubFetch()
    .mockResolvedValueOnce(Response.json(unavailable, { status: 503 }))
    .mockResolvedValueOnce(Response.json(healthy));
  render(<HealthStatus />);

  await screen.findByText(unavailable.message);
  screen.getByText("Request ID: abc123");

  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  await screen.findByText("Database: connected");
});

test("offers no retry when trying again can't help", async () => {
  stubFetch().mockResolvedValue(
    Response.json(
      { ...unavailable, message: "Nothing is here." },
      { status: 404 },
    ),
  );
  render(<HealthStatus />);
  await screen.findByText("Nothing is here.");
  expect(screen.queryByRole("button")).toBeNull();
});

test("explains a lost connection", async () => {
  stubFetch().mockRejectedValue(new TypeError("Failed to fetch"));
  render(<HealthStatus />);
  await screen.findByText(/can't be reached/);
});

test("explains an error page that isn't JSON", async () => {
  stubFetch().mockResolvedValue(
    new Response("<h1>Bad gateway</h1>", { status: 502 }),
  );
  render(<HealthStatus />);
  await screen.findByText(/status 502/);
});

test("refuses an answer with the wrong shape", async () => {
  stubFetch().mockResolvedValue(Response.json({ status: "fine" }));
  render(<HealthStatus />);
  await screen.findByText(/doesn't understand/);
});
