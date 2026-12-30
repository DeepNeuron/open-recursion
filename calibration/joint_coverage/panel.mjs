import { readFileSync } from "node:fs";

export const vectors = JSON.parse(readFileSync(new URL("vectors.json", import.meta.url)));
const roles = ["checklist", "signoff", "other"];
const worlds = roles.flatMap(a => roles.map(b => ({ a, b })));

// Independent oracle for exactly two IDs. In this order only bits 1 and 3
// represent one checklist and one sign-off. No call to the checker.
export function* families() {
  const good = (1 << 1) | (1 << 3);
  for (let mask = 1; mask < 512; mask++) {
    const assignments = worlds.filter((_, i) => mask & (1 << i));
    const expected = !(mask & good) ? "missing" :
      (mask & good) === mask ? "covered" : "unclear";
    yield { mask, assignments, expected };
  }
}
