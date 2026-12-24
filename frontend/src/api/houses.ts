import { z } from "zod";
import { getFile, getJson } from "./client";

const count = z.number().int();

const listSchema = z.object({
  total: count,
  export: z.object({ ready: count, left_out: count }),
  houses: z.array(
    z.object({
      id: count,
      address: z.string(),
      status: z.string(),
      open_questions: count,
      list_price: z.string().nullable(),
      sqft: z.string().nullable(),
      beds: z.string().nullable(),
      baths: z.string().nullable(),
    }),
  ),
});

const historySchema = z.object({
  field: z.string(),
  from_value: z.string().nullable(),
  to_value: z.string().nullable(),
  who: z.string(),
  is_person: z.boolean(),
  reason: z.string(),
  row: z.string().nullable(),
  file_name: z.string().nullable(),
  changed_at: z.iso.datetime({ offset: true }),
});

const houseSchema = z.object({
  id: count,
  address: z.string(),
  status: z.string(),
  open_questions: count,
  values: z.array(
    z.object({ field: z.string(), value: z.string().nullable() }),
  ),
  missing_fields: z.array(z.string()),
  history: z.array(historySchema),
  format_fixes: z.array(historySchema),
});

export type HouseList = z.infer<typeof listSchema>;
export type House = z.infer<typeof houseSchema>;
export type HistoryEntry = z.infer<typeof historySchema>;

/** `query` is the text after the question mark, such as "search=oak". */
export function getHouses(
  query: string,
  signal: AbortSignal,
): Promise<HouseList> {
  return getJson(
    query ? `/api/houses?${query}` : "/api/houses",
    listSchema,
    signal,
  );
}

export function getExport(): Promise<Blob> {
  return getFile("/api/houses/export.csv");
}

export function getHouse(id: string, signal: AbortSignal): Promise<House> {
  return getJson(`/api/houses/${encodeURIComponent(id)}`, houseSchema, signal);
}
