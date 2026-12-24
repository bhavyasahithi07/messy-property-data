import { fireEvent, screen, within } from "@testing-library/react";
import { expect, test } from "vitest";
import type { OpenQuestion } from "../api/reviews";
import { never, openApp, stubApi } from "../test/app";
import {
  blankQuestion,
  priceQuestion,
  sameHouseQuestion,
} from "../test/reviews";

function queueOf(...reviews: OpenQuestion[]) {
  return () => Response.json({ total: reviews.length, reviews });
}

function refusal(status: number, code: string, message: string) {
  return () => Response.json({ code, message, request_id: "r1" }, { status });
}

const saved = () => Response.json({ open_questions: 0 });

function bodyOf(fetchMock: ReturnType<typeof stubApi>): unknown {
  const post = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
  return JSON.parse(post?.[1]?.body as string);
}

function enterName(name = "Sam") {
  fireEvent.change(screen.getByLabelText("Your name"), {
    target: { value: name },
  });
  fireEvent.click(screen.getByRole("button", { name: "Save name" }));
}

function button(name: string | RegExp) {
  return screen.getByRole<HTMLButtonElement>("button", { name });
}

test("shows loading, then says when nothing is open", async () => {
  stubApi({ "GET /api/reviews": [queueOf()] });
  openApp("/review");
  screen.getByRole("status");
  await screen.findByText("Nothing needs you right now.");
});

test("an error can be tried again", async () => {
  stubApi({
    "GET /api/reviews": [
      refusal(503, "database_unavailable", "The app can't reach its database."),
      queueOf(),
    ],
  });
  openApp("/review");
  await screen.findByText("The app can't reach its database.");
  fireEvent.click(button("Try again"));
  await screen.findByText("Nothing needs you right now.");
});

test("a card shows the reason, each source's value and the suggestion", async () => {
  stubApi({ "GET /api/reviews": [queueOf(priceQuestion)] });
  openApp("/review");
  const card = await screen.findByRole("article", {
    name: "7562 Magnolia Blvd, Atlanta, GA",
  });
  within(card).getByText(priceQuestion.reason);
  const choices = within(card).getAllByRole<HTMLInputElement>("radio");
  expect(choices.map((choice) => choice.checked)).toEqual([true, false]);
  within(card).getByLabelText(/\$106,000.*Suggested.*Partner Feed, R0032/);
  within(card).getByLabelText(/\$103,000.*County Records, R0170/);
  within(card).getByText(/comes before County Records/);
});

test("rows with the same value can each be picked", async () => {
  const [first, second] = priceQuestion.options;
  if (!first || !second) throw new Error("The question has two options");
  const options = [first, { ...first, name: "R0142" }, second];
  stubApi({ "GET /api/reviews": [queueOf({ ...priceQuestion, options })] });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  const checked = () =>
    screen.getAllByRole<HTMLInputElement>("radio").map((r) => r.checked);
  expect(checked()).toEqual([true, false, false]);
  fireEvent.click(screen.getByLabelText(/R0142/));
  expect(checked()).toEqual([false, true, false]);
});

test("the name is asked once, and nothing can be answered without it", async () => {
  stubApi({ "GET /api/reviews": [queueOf(priceQuestion)] });
  const { unmount } = openApp("/review");
  await screen.findByText(priceQuestion.reason);
  expect(button("Approve $106,000").disabled).toBe(true);
  enterName();
  expect(button("Approve $106,000").disabled).toBe(false);

  unmount();
  openApp("/review");
  await screen.findByText(/Answering as Sam/);
  expect(screen.queryByLabelText("Your name")).toBeNull();
});

test("approve sends the chosen value and shows what is left", async () => {
  const fetchMock = stubApi({
    "GET /api/reviews": [queueOf(priceQuestion), queueOf()],
    "POST /api/reviews/1/answer": [saved],
  });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  enterName();
  fireEvent.click(screen.getByLabelText(/\$103,000/));
  fireEvent.click(button("Approve $103,000"));
  await screen.findByText("Saved. 0 questions left.");
  await screen.findByText("Nothing needs you right now.");
  expect(bodyOf(fetchMock)).toEqual({
    decision: "approve",
    name: "Sam",
    value: "103000",
    note: "",
  });
});

test("an answered card goes away at once, before the list reloads", async () => {
  const other = { ...blankQuestion, house: { id: 9, address: "9 Elm Ave" } };
  stubApi({
    "GET /api/reviews": [queueOf(priceQuestion, other), never],
    "POST /api/reviews/1/answer": [() => Response.json({ open_questions: 1 })],
  });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  enterName();
  fireEvent.click(button("Approve $106,000"));
  await screen.findByText("Saved. 1 question left.");
  const cards = screen.getAllByRole("article");
  expect(cards).toHaveLength(1);
  within(cards[0] as HTMLElement).getByText("9 Elm Ave");
  screen.getByText("1 open question. Price comes first.");
});

test("with no value to approve, a person can type one", async () => {
  const message =
    "Price $12 is below the $5,000 minimum. Write a reason to use it anyway.";
  const fetchMock = stubApi({
    "GET /api/reviews": [queueOf(blankQuestion), queueOf()],
    "POST /api/reviews/2/answer": [
      refusal(422, "reason_needed", message),
      saved,
    ],
  });
  openApp("/review");
  await screen.findByText(blankQuestion.reason);
  enterName();
  expect(button("Approve").disabled).toBe(true);
  expect(button("Save this value").disabled).toBe(true);
  fireEvent.change(screen.getByLabelText("Or type the right price"), {
    target: { value: "12" },
  });
  fireEvent.click(button("Save this value"));
  await screen.findByText(message);
  // What was typed is still there.
  fireEvent.change(screen.getByLabelText(/^Reason/), {
    target: { value: "Tax sale" },
  });
  fireEvent.click(button("Save this value"));
  await screen.findByText("Saved. 0 questions left.");
  const last = fetchMock.mock.calls.findLast(([, i]) => i?.method === "POST");
  expect(JSON.parse(last?.[1]?.body as string)).toEqual({
    decision: "edit",
    name: "Sam",
    value: "12",
    note: "Tax sale",
  });
});

test("reject sends the reason", async () => {
  const fetchMock = stubApi({
    "GET /api/reviews": [queueOf(priceQuestion), queueOf()],
    "POST /api/reviews/1/answer": [saved],
  });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  enterName();
  fireEvent.click(button("Reject house"));
  await screen.findByText("Saved. 0 questions left.");
  expect(bodyOf(fetchMock)).toMatchObject({ decision: "reject", note: "" });
});

test("an answered question says who was first, and can be refreshed", async () => {
  const message =
    "Ana already answered this question (edited). Your answer was not saved.";
  stubApi({
    "GET /api/reviews": [queueOf(priceQuestion), queueOf()],
    "POST /api/reviews/1/answer": [refusal(409, "already_answered", message)],
  });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  enterName();
  fireEvent.click(button("Approve $106,000"));
  await screen.findByText(message);
  fireEvent.click(button("Show open questions"));
  await screen.findByText("Nothing needs you right now.");
});

test("buttons are off while an answer is being saved", async () => {
  stubApi({
    "GET /api/reviews": [queueOf(priceQuestion)],
    "POST /api/reviews/1/answer": [never],
  });
  openApp("/review");
  await screen.findByText(priceQuestion.reason);
  enterName();
  fireEvent.click(button("Reject house"));
  expect(button("Reject house").disabled).toBe(true);
  expect(button("Approve $106,000").disabled).toBe(true);
});

test("the same-house question compares the rows and has two buttons", async () => {
  const fetchMock = stubApi({
    "GET /api/reviews": [queueOf(sameHouseQuestion), queueOf()],
    "POST /api/reviews/3/answer": [saved],
  });
  openApp("/review");
  const table = await screen.findByRole("table", {
    name: "What each row says",
  });
  const rows = within(table).getAllByRole("row");
  expect(rows[1]?.textContent).toBe("U0919957,000");
  expect(rows[2]?.textContent).toBe("U102019blank");
  enterName();
  expect(screen.queryByRole("button", { name: /Approve/ })).toBeNull();
  button("Same house");
  fireEvent.click(button("Different houses"));
  await screen.findByText("Saved. 0 questions left.");
  expect(bodyOf(fetchMock)).toEqual({
    decision: "different",
    name: "Sam",
    note: "",
  });
});

test("with two buildings, a person says which one it is", async () => {
  const buildings = [1, 2].map((number) => ({
    number,
    house_id: number,
    year_built: 1995,
    lot_sqft: 7000,
    property_type: null,
  }));
  const fetchMock = stubApi({
    "GET /api/reviews": [queueOf({ ...sameHouseQuestion, buildings })],
    "POST /api/reviews/3/answer": [saved],
  });
  openApp("/review");
  await screen.findByText(sameHouseQuestion.reason);
  enterName();
  button("Same as building 1");
  fireEvent.click(button("Same as building 2"));
  await screen.findByText("Saved. 0 questions left.");
  expect(bodyOf(fetchMock)).toMatchObject({ decision: "same", building: 2 });
});

test("says when only the first questions are shown", async () => {
  stubApi({
    "GET /api/reviews": [
      () => Response.json({ total: 80, reviews: [priceQuestion] }),
    ],
  });
  openApp("/review");
  await screen.findByText(
    "80 open questions. The first 1 is shown, price first.",
  );
});

test("the report links to the open questions", async () => {
  stubApi({
    "GET /api/imports": [() => Response.json({ total: 0, imports: [] })],
    "GET /api/reviews": [queueOf()],
  });
  openApp();
  fireEvent.click(screen.getByRole("link", { name: "Review" }));
  await screen.findByText("Nothing needs you right now.");
  expect(screen.getByLabelText("Upload CSV").closest("[hidden]")).toBeTruthy();
});
