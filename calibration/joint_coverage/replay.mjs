// Offline comparison. Use the real decoder and interceptor. Capture submissions
// locally and classify field presence without calling a verdict service.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { Message, Task } from "@a2a-js/sdk";
import { jobCheckInterceptor } from "@agent-field-lab/jobcheck";
import { checkCoverage } from "./coverage.mjs";
import { families, vectors } from "./panel.mjs";

const { requiredRoles: fields, tasks } = vectors;

async function strict(raw, rows, complete) {
  const task = Task.fromJSON(raw);
  const certain = role => (_, artifact) =>
    complete === true && rows.length > 0 &&
    rows.every(row => row[artifact.artifactId] === role);
  const items = Object.fromEntries(fields.map(role => [role, certain(role)]));
  const submissions = [];
  const client = {
    async open(expect) { return { expect, offer: { expect } }; },
    async check(_, submission) {
      submissions.push(submission);
      return { verdict: "capture" };
    },
  };
  const hook = jobCheckInterceptor(client, {
    expect: () => ({ fields }), items, ignore: certain("other"),
  });
  const message = Message.fromJSON({
    messageId: "m", role: "ROLE_USER", parts: [{ text: "Checklist and sign-off" }],
  });
  const args = { input: { method: "sendMessage", value: { message } }, options: {} };
  await hook.before(args);
  await hook.after({ ...args, result: { method: "sendMessage", value: task } });
  const final = raw.status.state === "TASK_STATE_COMPLETED";
  assert.equal(submissions.length, final ? 1 : 0);
  if (!final || submissions[0].outcome === "unreadable") return "unclear";
  return fields.every(role => Object.hasOwn(submissions[0].result, role))
    ? "covered" : "missing";
}

assert.deepEqual(Task.fromJSON(tasks.omitted), Task.fromJSON(tasks.empty));
const differences = [];
for (const [i, c] of vectors.cases.entries()) {
  const task = tasks[c.task];
  const before = await strict(task, c.assignments, c.complete);
  const after = checkCoverage(task, fields, c.assignments, c.complete);
  assert.equal(after, c.expected);
  if (before !== after) differences.push(i + 1);
}
assert.deepEqual(differences, [1, 4, 6, 7, 10]);
console.log("Named differences (1-based)", differences);

const lean = process.argv.includes("--lean")
  ? readFileSync(0, "utf8").trim().split(/\r?\n/) : null;
if (lean) assert.equal(lean.length, 511);
const recovered = { covered: 0, missing: 0 };
let preserved = 0, mixed = 0;
for (const { mask, assignments, expected } of families()) {
  const before = await strict(tasks.two, assignments, true);
  const after = checkCoverage(tasks.two, fields, assignments, true);
  assert.equal(after, expected, "mask " + mask);
  if (lean) assert.equal(lean[mask - 1], before + " " + after, "Lean mask " + mask);
  if (before !== "unclear") {
    assert.equal(after, before, "changed a definite answer on mask " + mask);
    preserved++;
  } else if (after === "unclear") {
    mixed++;
  } else {
    recovered[after]++;
  }
}
assert.deepEqual({ preserved, recovered, mixed },
  { preserved: 7, recovered: { covered: 1, missing: 122 }, mixed: 381 });
console.log({ preserved, recovered, mixed });
if (lean) console.log("Both columns matched Lean for every family.");
