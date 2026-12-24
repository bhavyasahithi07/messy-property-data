import { z } from "zod";
import { getJson, postJson } from "./client";

const questionSchema = z.object({
  id: z.number().int(),
  house: z.object({ id: z.number().int(), address: z.string() }),
  question: z.enum(["Which value is right?", "Is this the same house?"]),
  field: z.string().nullable(),
  reason: z.string(),
  options: z.array(
    z.object({
      raw_row_id: z.number().int().nullable(),
      name: z.string(),
      source: z.string().nullable(),
      field: z.string(),
      original: z.string(),
      value: z.string().nullable(),
      level: z.enum(["fine", "suspicious", "impossible", "missing"]),
      reason: z.string().nullable(),
    }),
  ),
  suggested_value: z.string().nullable(),
  suggestion_reason: z.string().nullable(),
  buildings: z.array(z.object({ number: z.number().int() })),
});

const queueSchema = z.object({
  total: z.number().int(),
  reviews: z.array(questionSchema),
});

const answeredSchema = z.object({ open_questions: z.number().int() });

export type OpenQuestion = z.infer<typeof questionSchema>;
export type ReviewQueue = z.infer<typeof queueSchema>;
export type Answered = z.infer<typeof answeredSchema>;

export type Answer = {
  decision: "approve" | "edit" | "reject" | "same" | "different";
  note: string;
  value?: string;
  building?: number;
};

export function getReviews(signal: AbortSignal): Promise<ReviewQueue> {
  return getJson("/api/reviews", queueSchema, signal);
}

export function answerReview(
  id: number,
  name: string,
  answer: Answer,
): Promise<Answered> {
  return postJson(`/api/reviews/${String(id)}/answer`, answeredSchema, {
    ...answer,
    name,
  });
}
