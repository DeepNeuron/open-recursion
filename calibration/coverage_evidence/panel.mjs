import { plan } from "./planner.mjs";

const [arg, menu, goal] = process.argv.slice(2);
if (arg) {
  console.log(JSON.stringify(plan(Number(arg), menu, goal), null, 2));
} else {
  console.log("mask,role,binary,bind_role,bind_binary,first_role,first_binary,first_bind_role,first_bind_binary");
  for (let mask = 1; mask < 512; mask++) {
    const trees = ["coverage", "bind"].flatMap(g =>
      ["role", "binary"].map(m => plan(mask, m, g)));
    if (trees[0].depth > 0) {
      console.log([mask, ...trees.map(t => t.depth), ...trees.map(t => t.ask)].join(","));
    }
  }
}
