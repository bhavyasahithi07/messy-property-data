/** Turn the API's names and numbers into plain words. */

const COLUMN_NAMES: Record<string, string> = {
  list_price: "price",
  zip: "ZIP",
  arv_estimate: "ARV",
  repair_estimate: "repairs",
  rent_estimate_monthly: "rent",
  lot_sqft: "lot size",
  record_id: "record ID",
  status: "listing status",
};

const RULE_NAMES: Record<string, string> = {
  format: "Tidied the format",
  "city spelling": "Corrected a city's spelling",
  "source name": "Matched another name for a source",
  "day and month order learned from the file":
    "Worked out which number is the day",
  "filled from another row for the same house":
    "Filled a gap from another row for the same house",
  "different estimates settled": "Chose between different estimates",
};

export function columnName(column: string): string {
  return COLUMN_NAMES[column] ?? column.replaceAll("_", " ");
}

export function ruleName(rule: string): string {
  return RULE_NAMES[rule] ?? capitalize(rule);
}

export function capitalize(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1);
}

export function formatNumber(value: number): string {
  return value.toLocaleString("en-US");
}

const MONEY = new Set([
  "list_price",
  "arv_estimate",
  "repair_estimate",
  "rent_estimate_monthly",
]);
const PLAIN = new Set(["zip", "year_built", "listed_date"]);

export function formatValue(field: string, value: string): string {
  const number = Number(value);
  if (PLAIN.has(field) || Number.isNaN(number)) return value;
  return `${MONEY.has(field) ? "$" : ""}${formatNumber(number)}`;
}

/** For a value of one house. History can hold several values as one text. */
export function valueOrBlank(field: string, value: string | null): string {
  if (value === null) return "blank";
  // Quotes show a space that was removed. Without them both sides look equal.
  return value === value.trim() ? formatValue(field, value) : `"${value}"`;
}

const STATUS_NAMES: Record<string, string> = {
  "waiting for review": "Needs review",
};

export function statusName(status: string): string {
  return STATUS_NAMES[status] ?? capitalize(status);
}

/** "1 row" or "2 rows". */
export function counted(value: number, one: string, many: string): string {
  return `${formatNumber(value)} ${value === 1 ? one : many}`;
}

/** In the viewer's own time zone, which is named so nobody has to guess. */
export function formatTime(moment: string): string {
  return new Date(moment).toLocaleString("en-US", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
    timeZoneName: "short",
  });
}
