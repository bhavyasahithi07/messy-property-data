import { z } from "zod";
import { getJson } from "./client";

const healthSchema = z.object({
  status: z.literal("ok"),
  database: z.literal("connected"),
});

export type Health = z.infer<typeof healthSchema>;

export function getHealth(signal: AbortSignal): Promise<Health> {
  return getJson("/api/health", healthSchema, signal);
}
