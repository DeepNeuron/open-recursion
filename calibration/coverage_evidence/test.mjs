import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { advance, maskOf, plan } from "./planner.mjs";

const here = new URL(".", import.meta.url);
const table = readFileSync(new URL("plans.csv", here), "utf8");
assert.equal(execFileSync(process.execPath, ["panel.mjs"],
  { cwd: fileURLToPath(here), encoding: "utf8" }), table);
if (process.argv.includes("--lean")) {
  const lean = readFileSync(0, "utf8").trim().split(/\r?\n/);
  const js = table.trim().split("\n").slice(1).map(s => s.split(",").slice(0, 5).join(","));
  assert.deepEqual(lean, js);
}

const roles = ["checklist", "signoff", "other"];
let runs = 0;
for (let mask = 1; mask < 512; mask++) {
  const indexes = Array.from({ length: 9 }, (_, i) => i).filter(i => mask & (1 << i));
  const rows = indexes.map(i => ({ a: roles[Math.floor(i / 3)], b: roles[i % 3] }));
  assert.equal(maskOf([...rows].reverse()), mask);
  for (const menu of ["role", "binary"]) {
    for (const goal of ["coverage", "bind"]) {
      const tree = plan(mask, menu, goal);
      let worst = 0;
      for (const [j, row] of rows.entries()) {
        let node = tree, cost = 0;
        while (node.ask) {
          const [id, role] = node.ask.split("=");
          assert.ok(["a", "b"].includes(id));
          assert.ok(menu === "role" ? role === undefined : roles.includes(role));
          const answer = menu === "role" ? row[id] : row[id] === role ? "yes" : "no";
          node = advance(node, answer);
          cost++;
        }
        const i = indexes[j];
        const expected = i !== 1 && i !== 3 ? "missing" :
          goal === "coverage" ? "covered" : i === 1 ? "b" : "a";
        assert.equal(node.verdict, expected, JSON.stringify({ mask, i, goal, menu }));
        worst = Math.max(worst, cost);
        runs++;
      }
      assert.equal(tree.depth, worst);
    }
  }
}
assert.equal(runs, 9216);
assert.throws(() => plan(0));
assert.throws(() => plan(512));
assert.throws(() => maskOf([{ a: "checklist", b: "unknown" }]));
assert.throws(() => maskOf([]));
assert.equal(advance(plan(14, "binary"), undefined).verdict, "unclear");
assert.equal(advance(plan(3, "role"), "other").verdict, "unclear");
console.log(runs, "truthful paths passed across all 511 families and four settings");
