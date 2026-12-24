import type { OpenQuestion } from "../api/reviews";

const option = {
  raw_row_id: 1,
  name: "R0032",
  source: "Partner Feed",
  field: "list_price",
  original: "106000",
  value: "106000",
  level: "fine",
  reason: null,
} as const;

export const priceQuestion: OpenQuestion = {
  id: 1,
  house: { id: 28, address: "7562 Magnolia Blvd, Atlanta, GA" },
  question: "Which value is right?",
  field: "list_price",
  reason: "Rows disagree: $106,000 (R0032), $103,000 (R0170)",
  options: [
    option,
    {
      ...option,
      raw_row_id: 3,
      name: "R0170",
      source: "County Records",
      original: "$103,000",
      value: "103000",
    },
  ],
  suggested_value: "106000",
  suggestion_reason: "Partner Feed comes before County Records for this field",
  buildings: [],
};

export const blankQuestion: OpenQuestion = {
  ...priceQuestion,
  id: 2,
  reason: "No usable value: R0010 (blank)",
  options: [
    {
      ...option,
      name: "R0010",
      original: "",
      value: null,
      level: "missing",
      reason: "blank",
    },
  ],
  suggested_value: null,
  suggestion_reason: null,
};

export const sameHouseQuestion: OpenQuestion = {
  ...priceQuestion,
  id: 3,
  house: { id: 40, address: "40 Lake Rd, Dallas, TX" },
  question: "Is this the same house?",
  field: null,
  reason: "Year built differs: 1995 (U09), 2019 (U10)",
  options: [
    { ...option, name: "U09", field: "year_built", value: "1995" },
    {
      ...option,
      raw_row_id: 2,
      name: "U10",
      field: "year_built",
      value: "2019",
    },
    { ...option, name: "U09", field: "lot_sqft", value: "7000" },
    { ...option, raw_row_id: 2, name: "U10", field: "lot_sqft", value: null },
  ],
  suggested_value: null,
  suggestion_reason: null,
};
