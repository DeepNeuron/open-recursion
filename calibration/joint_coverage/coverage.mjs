// Client-side presence only. Pass a validated raw Task, before SDK defaults.
// Each assignment maps every artifact ID to one agreed role or "other".
// complete asserts exhaustive evidence for this exact final inventory.
export function checkCoverage(task, required, assignments, complete) {
  if (task?.status?.state !== "TASK_STATE_COMPLETED" ||
      !Object.hasOwn(task, "artifacts") || !Array.isArray(task.artifacts) ||
      complete !== true || !Array.isArray(assignments) || !assignments.length ||
      !Array.isArray(required) || !required.length) return "unclear";

  const roles = new Set(required);
  if (roles.size !== required.length || roles.has("other")) return "unclear";
  for (const role of roles) {
    if (typeof role !== "string" || !role.trim()) return "unclear";
  }

  const ids = new Set();
  for (const artifact of task.artifacts) {
    const id = artifact?.artifactId;
    if (typeof id !== "string" || !id.trim() || ids.has(id)) return "unclear";
    ids.add(id);
  }

  let covered = false;
  let missing = false;
  for (const row of assignments) {
    if (!row || typeof row !== "object" || Array.isArray(row) ||
        Object.keys(row).length !== ids.size) return "unclear";
    const seen = new Set();
    for (const id of ids) {
      if (!Object.hasOwn(row, id)) return "unclear";
      const role = row[id];
      if (role === "other") continue;
      if (!roles.has(role)) return "unclear";
      seen.add(role);
    }
    // Accumulate conclusions, never candidate roles, across alternatives.
    if (seen.size === roles.size) covered = true;
    else missing = true;
    if (covered && missing) return "unclear";
  }
  return covered ? "covered" : "missing";
}
