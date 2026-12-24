import { useState } from "react";

const KEY = "reviewer-name";

/** Asked once, then kept in this browser. */
export function useReviewerName(): [string, (name: string) => void] {
  const [name, setName] = useState(() => localStorage.getItem(KEY) ?? "");
  return [
    name,
    (next) => {
      localStorage.setItem(KEY, next);
      setName(next);
    },
  ];
}
