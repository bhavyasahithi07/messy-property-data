import { z } from "zod";
import { postJson } from "./client";

const clearedSchema = z.object({ houses_deleted: z.number().int() });

export const CONFIRMATION = "CLEAR";

export async function clearData(): Promise<void> {
  await postJson("/api/clear", clearedSchema, { confirm: CONFIRMATION });
}
