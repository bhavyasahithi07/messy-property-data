import type { House, HouseList } from "../api/houses";

export const houseList: HouseList = {
  total: 120,
  export: { ready: 105, left_out: 15 },
  houses: [
    {
      id: 28,
      address: "7562 Magnolia Blvd, Atlanta, GA",
      status: "waiting for review",
      open_questions: 1,
      list_price: null,
      sqft: "1453",
      beds: "5",
      baths: "1.5",
    },
    {
      id: 7,
      address: "2881 Sycamore St, Atlanta, GA",
      status: "complete",
      open_questions: 0,
      list_price: "271000",
      sqft: "2169",
      beds: "3",
      baths: "2.5",
    },
  ],
};

const entry = {
  field: "list_price",
  from_value: "103000",
  to_value: "106000",
  who: "Sam",
  is_person: true,
  reason: "Approved the value from R0032",
  row: "R0032",
  file_name: "messy-properties.csv",
  changed_at: "2026-12-24T00:05:16Z",
};

export const house: House = {
  id: 28,
  address: "7562 Magnolia Blvd, Atlanta, GA",
  status: "has gaps",
  open_questions: 0,
  values: [
    { field: "zip", value: null },
    { field: "list_price", value: "106000" },
    { field: "status", value: "Pending" },
  ],
  missing_fields: ["zip"],
  history: [
    entry,
    {
      ...entry,
      field: "sqft",
      from_value: null,
      to_value: "1453",
      who: "filled from another row",
      is_person: false,
      reason: "Taken from R0170",
      row: "R0170",
    },
  ],
  format_fixes: [
    {
      ...entry,
      field: "source",
      from_value: "LEGACY",
      to_value: "Legacy",
      who: "format",
      is_person: false,
      reason: "The same value, written in the standard way",
    },
  ],
};
