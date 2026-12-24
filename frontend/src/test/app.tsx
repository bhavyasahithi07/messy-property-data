import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { vi } from "vitest";
import { App } from "../App";

type Answer = () => Response | Promise<Response>;

/**
 * Answer requests such as "GET /api/imports". The last answer for an address
 * is used again for every later request.
 */
export function stubApi(answers: Record<string, Answer[]>) {
  const fetchMock = vi.fn<typeof fetch>((input, init) => {
    const address = input instanceof Request ? input.url : input.toString();
    const key = `${init?.method ?? "GET"} ${address}`;
    const queue = answers[key];
    const answer = queue && queue.length > 1 ? queue.shift() : queue?.[0];
    if (!answer) throw new Error(`The test has no answer for ${key}`);
    return Promise.resolve(answer());
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

export function never(): Promise<Response> {
  return new Promise<Response>(() => undefined);
}

export function openApp(address = "/") {
  return render(
    <MemoryRouter initialEntries={[address]}>
      <App />
    </MemoryRouter>,
  );
}
