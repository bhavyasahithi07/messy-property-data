import { z } from "zod";

const errorBodySchema = z.object({
  code: z.string(),
  message: z.string(),
  request_id: z.string(),
});

export class ApiError extends Error {
  readonly code: string | null;
  readonly requestId: string | null;
  readonly canRetry: boolean;

  constructor(
    message: string,
    requestId: string | null,
    canRetry: boolean,
    code: string | null = null,
  ) {
    super(message);
    this.code = code;
    this.name = "ApiError";
    this.requestId = requestId;
    this.canRetry = canRetry;
  }
}

async function readJson(response: Response): Promise<unknown> {
  try {
    return await response.json();
  } catch {
    // Render's own error pages are HTML. The schemas turn this into an error.
    return null;
  }
}

function toApiError(status: number, body: unknown): ApiError {
  const canRetry = status >= 500;
  const parsed = errorBodySchema.safeParse(body);
  if (!parsed.success) {
    return new ApiError(
      `The app isn't answering properly (status ${String(status)}). Wait a minute and try again.`,
      null,
      canRetry,
    );
  }
  const { message, request_id: requestId, code } = parsed.data;
  return new ApiError(message, requestId, canRetry, code);
}

async function reach(path: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(path, init);
  } catch {
    throw new ApiError(
      "The app can't be reached. Check your connection and try again.",
      null,
      true,
    );
  }
}

export async function getFile(path: string): Promise<Blob> {
  const response = await reach(path);
  if (!response.ok) {
    throw toApiError(response.status, await readJson(response));
  }
  return response.blob();
}

async function send<T>(
  path: string,
  schema: z.ZodType<T>,
  init: RequestInit,
): Promise<T> {
  const response = await reach(path, init);
  const body = await readJson(response);
  if (!response.ok) {
    throw toApiError(response.status, body);
  }

  const parsed = schema.safeParse(body);
  if (!parsed.success) {
    throw new ApiError(
      "The app sent an answer this page doesn't understand. Refresh the page and try again.",
      response.headers.get("X-Request-ID"),
      true,
    );
  }
  return parsed.data;
}

export function getJson<T>(
  path: string,
  schema: z.ZodType<T>,
  signal: AbortSignal,
): Promise<T> {
  return send(path, schema, { signal });
}

export function postJson<T>(
  path: string,
  schema: z.ZodType<T>,
  body: unknown,
): Promise<T> {
  return send(path, schema, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function postFile<T>(
  path: string,
  schema: z.ZodType<T>,
  file: File,
): Promise<T> {
  const body = new FormData();
  body.append("file", file);
  return send(path, schema, { method: "POST", body });
}
