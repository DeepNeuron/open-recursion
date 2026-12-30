// Evidence acquisition on the two-ID panel from Open Recursion #409.
// A mask encodes a validated, exhaustive family for one final snapshot.
const roles = ["checklist", "signoff", "other"];
const worlds = roles.flatMap(a => roles.map(b => ({ a, b })));
const ids = ["a", "b"];
const menus = {
  role: ids,
  binary: ids.flatMap(id => roles.map(r => id + "=" + r)),
};

export function maskOf(rows) {
  if (!Array.isArray(rows) || !rows.length) throw new Error("empty evidence");
  let mask = 0;
  for (const row of rows) {
    if (!row || typeof row !== "object" || Array.isArray(row) ||
        Object.keys(row).length !== 2 || !ids.every(id => Object.hasOwn(row, id))) {
      throw new Error("expected IDs a and b");
    }
    const i = worlds.findIndex(w => w.a === row.a && w.b === row.b);
    if (i < 0) throw new Error("unknown role");
    mask |= 1 << i;
  }
  return mask;
}

function outcome(w, goal) {
  if (w.a === "signoff" && w.b === "checklist") return goal === "bind" ? "a" : "covered";
  if (w.a === "checklist" && w.b === "signoff") return goal === "bind" ? "b" : "covered";
  return "missing";
}

function partition(mask, question) {
  const [id, role] = question.split("=");
  const parts = {};
  for (const [i, w] of worlds.entries()) {
    if (!(mask & (1 << i))) continue;
    const answer = role === undefined ? w[id] : w[id] === role ? "yes" : "no";
    parts[answer] = (parts[answer] ?? 0) | (1 << i);
  }
  return parts;
}

// Return one minimum worst-case policy. Ties use the declared menu order.
export function plan(mask, menu = "binary", goal = "coverage") {
  if (!Number.isInteger(mask) || mask < 1 || mask > 511) throw new Error("invalid mask");
  if (!Object.hasOwn(menus, menu) || !["coverage", "bind"].includes(goal)) {
    throw new Error("invalid menu or goal");
  }
  const memo = new Map();
  function solve(state) {
    if (memo.has(state)) return memo.get(state);
    const labels = new Set(worlds.filter((_, i) => state & (1 << i))
      .map(w => outcome(w, goal)));
    if (labels.size === 1) return { depth: 0, verdict: [...labels][0] };

    let best;
    for (const ask of menus[menu]) {
      const parts = Object.entries(partition(state, ask));
      if (parts.length < 2) continue;
      const next = Object.fromEntries(parts.map(([a, sub]) => [a, solve(sub)]));
      const depth = 1 + Math.max(...Object.values(next).map(t => t.depth));
      if (!best || depth < best.depth) best = { depth, ask, next };
    }
    if (!best) throw new Error("no separating observation");
    memo.set(state, best);
    return best;
  }
  return solve(mask);
}

// Never reinterpret a missing or contradictory answer as evidence of absence.
export function advance(tree, answer) {
  if (tree.next && typeof answer === "string" && Object.hasOwn(tree.next, answer)) {
    return tree.next[answer];
  }
  return { verdict: "unclear" };
}
