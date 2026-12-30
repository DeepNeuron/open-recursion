import assert from "node:assert/strict";
import { checkCoverage } from "./coverage.mjs";
import { families, vectors } from "./panel.mjs";

const { tasks, requiredRoles: required, cases } = vectors;
assert.equal(cases.length, 17);
for (const c of cases) {
  assert.equal(checkCoverage(tasks[c.task], required, c.assignments, c.complete),
    c.expected, c.name);
}

const reversed = { ...tasks.two, artifacts: [...tasks.two.artifacts].reverse() };
const counts = { covered: 0, missing: 0, unclear: 0 };
for (const { mask, assignments, expected } of families()) {
  const got = checkCoverage(tasks.two, required, assignments, true);
  assert.equal(got, expected, "mask " + mask);
  counts[got]++;
  assert.equal(checkCoverage(reversed, [...required].reverse(),
    [...assignments].reverse(), true), expected);
  assert.equal(checkCoverage(tasks.two, required, assignments, false), "unclear");
}
assert.deepEqual(counts, { covered: 3, missing: 127, unclear: 381 });

const good = { a: "checklist", b: "signoff" };
const check = (task, rows, roles = required) => checkCoverage(task, roles, rows, true);
const inventory = (...ids) => ({ ...tasks.two, artifacts: ids.map(artifactId => ({ artifactId })) });
for (const bad of [null, [], {}, { ...good, z: "other" }, { ...good, a: "unknown" }]) {
  assert.equal(check(tasks.two, [good, bad]), "unclear");
}
for (const roles of [[], ["other"], ["checklist", "checklist"], [""]]) {
  assert.equal(check(tasks.two, [good], roles), "unclear");
}
for (const id of [null, "", " ", "a"]) {
  assert.equal(check(inventory("a", id), [good]), "unclear");
}
assert.equal(check(inventory("a", "b", "c"), [{ ...good, c: "review" },
  { a: "review", b: "checklist", c: "signoff" }], [...required, "review"]), "covered");
assert.equal(check(inventory("a", "b", "c"), [{ ...good, c: "checklist" }]), "covered");
console.log("17 vectors and 511 families passed", counts);
