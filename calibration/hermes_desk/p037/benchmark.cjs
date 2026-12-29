const {readFileSync} = require("node:fs");
const {createHash} = require("node:crypto");

function readLog(id, expected) {
  const raw = readFileSync("calibration/hermes_desk/p" + id + "/calls.jsonl");
  check(createHash("sha256").update(raw).digest("hex") === expected, "Unexpected log " + id);
  return raw.toString("utf8").trim().split("\n").map(line => JSON.parse(line));
}


// PARALLAX-037. Pure finite replay, no inference or fitted model.
// Counts are small integers. Only the probability arithmetic needs BigInt.
const domains = ["healthcare", "trading", "construction"];
const roles = ["quotes", "charts", "momentum", "tape", "scanner", "alerts"];
const layouts = ["012", "021", "102", "120", "201", "210"];
const clauses = [..."AOX"].flatMap(g => [..."123"].flatMap(i => [..."123"].map(j => g+i+j)));
const programs = clauses.flatMap(a => clauses.map(b => a+b));
const dual = c => c.replace(/[AO]/g, g => g === "A" ? "O" : "A");
const shape = (code, k) => code[k] + (code[k+1] === code[k+2] ? "=" : "!");

function check(ok, message) {
  if (!ok) throw new Error(message);
}

function fraction(a, b = 1n) {
  let x = a, y = b;
  while (y) [x, y] = [y, x % y];
  return [a / x, b / x];
}
const zero = fraction(0n);
const plus = ([a,b], [c,d]) => fraction(a*d+b*c, b*d);
const scale = ([a,b], n, d) => fraction(a*BigInt(n), b*BigInt(d));
const sum = terms => terms.reduce(plus, zero);
const gt = ([a,b], [c,d]) => a*d > b*c;
const exact = x => x.join("/");

// Restricted growth strings enumerate partitions without renaming duplicates.
function partitions(w = "") {
  if (w.length === 4) return [w];
  const next = 1 + Math.max(-1, ...[...w].map(Number));
  return Array.from({length: next+1}, (_,i) => partitions(w+i)).flat();
}

function bits(w, links) {
  return links.map(([a,b]) => Number(w[a] === w[b]));
}

function conflicts() {
  const worlds = partitions().map(w => ({
    old: bits(w, [[0,1],[1,2],[2,3]]).join(""),
    signals: bits(w, [[0,2],[0,3],[1,3]]),
    pass: new Set(w).size >= 3,
  }));
  const pairs = worlds.flatMap((u,i) => worlds.slice(i+1)
    .filter(v => u.old === v.old && u.pass !== v.pass).map(v => [u,v]));
  check(worlds.length === 15 && pairs.length === 7, "panel changed");
  return pairs;
}

function catalog(order, reversed) {
  const pairs = conflicts();
  function emit(w, c) {
    const k = w.old === "000" ? 0 : 3;
    const read = i => w.signals[order[c[i]-1]] ^ Number(reversed);
    const a = read(k+1), b = read(k+2);
    return c[k] === "A" ? a & b : c[k] === "O" ? a | b : a ^ b;
  }
  const errors = new Map(programs.map(c => [c, pairs.reduce((m,[u,v],i) =>
    m | (Number(emit(u,c) === emit(v,c)) << i), 0)]));
  const sizes = Array.from({length: 128}, (_,m) =>
    programs.filter(c => !(errors.get(c) & m)).length);
  check(sizes[0] === 729 && sizes[127] === 12, "invalid catalog");

  // Always minimize the unweighted survivor count, with stable pair order.
  function teach(m, bad) {
    let best;
    for (let bit=1; bit<128; bit*=2) {
      if (!(bad & bit)) continue;
      const more = m | bit;
      if (best === undefined || sizes[more] < sizes[best]) best = more;
    }
    check(best !== undefined && sizes[best] < sizes[m], "no progress");
    return best;
  }
  return {errors, teach};
}

function rows(openings, calls, panels) {
  const starts = new Map(openings.map(r => [r.id, r.answer]));
  const edits = new Map(calls.map(r => [r.id, r.answer]));
  check(starts.size === openings.length && starts.size === 144, "opening log");
  check(edits.size === calls.length && edits.size === 324, "repair log");
  return layouts.flatMap((_, i) => roles.map(role => {
    const id = i + "/" + role;
    const {errors, teach} = panels[i];
    const start = starts.get("opening/" + id);
    let c = start, memory = 0;
    for (let t=1; t<=3; t++) {
      check(errors.get(c) > 0, "invalid starting rule or early success");
      memory = teach(memory, errors.get(c));
      c = edits.get(t + "/guarded/" + id);
      check(errors.has(c) && !(errors.get(c) & memory), "invalid guarded edit");
    }
    return {i, role, domain: domains[Math.floor(i/2)], start,
            final: c, won: errors.get(c) === 0};
  }));
}

// Only shape frequencies cross domains. Digits, role and layout are discarded.
function weights(archive, domain, mode) {
  const pool = archive.filter(r => r.domain !== domain);
  check(pool.length === 24, "held-out fold");
  const wins = pool.filter(r => r.won);
  const examples = mode === "all" ? pool : wins;
  const count = (c,k) => examples.filter(r => shape(r.final,k) === shape(c,k)).length;
  function term(c,k) {
    if (mode === "uniform") return 1;
    // Multiply by 24 to clear the all-final control's fractional pseudocount.
    if (mode === "all") return pool.length + wins.length * count(c,k);
    return 1 + count(c,k);
  }
  return c => term(c,0) * term(c,3);
}

function policy(panel, weight) {
  // Aggregate by failure set, retaining the full weight of every spelling.
  const mass = new Map();
  for (const [c,bad] of panel.errors)
    mass.set(bad, (mass.get(bad) || 0) + weight(c));
  const memo = new Map();
  function solve(m, left) {
    if (!left) return zero;
    const key = 128*left+m;
    if (memo.has(key)) return memo.get(key);
    const next = new Map();
    let total = 0;
    for (const [bad,w] of mass) {
      if (bad & m) continue;
      total += w;
      if (!bad || left === 1) continue;
      const more = panel.teach(m, bad);
      next.set(more, (next.get(more) || 0) + w);
    }
    check(total > 0, "empty guard");
    let result = fraction(BigInt(mass.get(0)), BigInt(total));
    for (const [more,w] of next)
      result = plus(result, scale(solve(more,left-1), w, total));
    memo.set(key,result);
    return result;
  }
  return start => {
    const m = panel.teach(0, panel.errors.get(start));
    return [1,2,3].map(left => solve(m,left));
  };
}

function evaluate(openings, calls) {
  const normal = layouts.map(l => catalog(l,false));
  const flipped = layouts.map(l => catalog(l,true));
  for (const [i,panel] of normal.entries())
    for (const [c,m] of panel.errors)
      check(flipped[i].errors.get(dual(c)) === m, "duality");
  const archive = rows(openings, calls, normal);
  check(archive.filter(r => r.won).length === 6, "036 success count");
  const answer = {};
  for (const mode of ["uniform","all","learned","flipUniform","flipFrozen","flipMapped"]) {
    const reversed = mode.startsWith("flip");
    const engines = layouts.map((_,i) => {
      const w = weights(archive, domains[Math.floor(i/2)], mode === "flipUniform" ? "uniform" : mode);
      return policy((reversed ? flipped : normal)[i], mode === "flipMapped" ? c => w(dual(c)) : w);
    });
    const data = archive.map(r => ({...r, p: engines[r.i](reversed ? dual(r.start) : r.start)}));
    const totals = (key, labels) => Object.fromEntries(labels.map(k =>
      [k, sum(data.filter(r => r[key] === k).map(r => r.p[2]))]));
    answer[mode] = {
      curve: [0,1,2].map(t => sum(data.map(r => r.p[t]))),
      domains: totals("domain",domains), roles: totals("role",roles),
      cases: data.map(r => r.p.map(exact)),
    };
  }
  for (const [a,b] of [["uniform","flipUniform"], ["learned","flipMapped"]])
    check(JSON.stringify(answer[a].cases) === JSON.stringify(answer[b].cases), "transport");
  check(exact(answer.uniform.curve[2]) === "1373121437/98415000", "036 baseline");
  const supports = domains.every(d => gt(answer.learned.domains[d],answer.uniform.domains[d]));
  return {outcome: supports ? "supports" : "refutes", answer};
}


// Independent forward pass using explicit collisions and individual programs.
function audit(openings,calls,report) {
  const pairs = ["0010 0012","0100 0122","0101 0102","0101 0120",
                 "0101 0121","0101 0123","0110 0112"].map(s => s.split(" "));
  const orders = ["13 14 24","13 24 14","14 13 24","14 24 13","24 13 14","24 14 13"];
  const patterns = [];
  for (const a of "AOX") for (let b=1;b<=3;b++) for(let d=1;d<=3;d++)
    patterns.push(a+b+d);
  function outcomes(i,rev) {
    const links = orders[i].split(" ");
    const flags = (w,c) => {
      const [op,x,y] = c.slice(/(.)\1/.test(w) ? 3 : 0);
      const test = k => {
        const [a,b] = links[k-1];
        return (w[a-1] === w[b-1]) !== rev;
      };
      return op === "O" ? test(x)||test(y) : op === "X" ? test(x)!==test(y) : test(x)&&test(y);
    };
    return patterns.flatMap(a => patterns.map(b => {
      const errors = pairs.map(([u,v],j) => flags(u,a+b) === flags(v,a+b) ? j : -1).filter(e => e>=0);
      return {a,b,errors};
    }));
  }

  const final = calls.filter(r => r.id.startsWith("3/guarded/"));
  const keys = ["quotes","charts","momentum","tape","scanner","alerts"];
  const bank = orders.map((_,i) => outcomes(i,false));
  const demos = final.map(r => {
    const i = Number(r.id.split("/")[2]);
    const row = bank[i].find(c => c.a+c.b===r.answer);
    return {i,...row};
  });
  let checks = 0;
  for(const [i,order] of orders.entries()) {
    const pool = demos.filter(d => (d.i>>1)!==(i>>1));
    const solved = pool.filter(d => !d.errors.length);
    const inverted = outcomes(i,true);
    const swap = c => [...c].map(a => ({O:"A",A:"O"}[a]||a)).join("");
    for (const mode of ["learned","uniform","all","flipUniform","flipMapped","flipFrozen"]) {
      const flip = mode.startsWith("flip");
      const all = mode === "all";
      function matches(c,d) {
        const gate = mode==="flipMapped" ? swap(d[0]) : d[0];
        return c[0]===gate && (c[1]===c[2])===(d[1]===d[2]);
      }
      const candidates = (flip ? inverted : bank[i]).map(c => {
        let w = 1;
        if (!mode.toLowerCase().includes("uniform")) {
          for (const side of ["a","b"]) {
            const hits = (all?pool:solved).filter(e=>matches(c[side],e[side])).length;
            w *= 1 + hits*(all ? solved.length/pool.length : 1);
          }
        }
        return {...c,w};
      });
      const seen = new Map();
      function options(memory) {
        const id = memory.slice().sort().join("");
        if (seen.has(id)) return seen.get(id);
        const kept = candidates.filter(c => c.errors.every(j=>!memory.includes(j)));
        const w = kept.reduce((a,c)=>a+c.w,0);
        const value = {kept,w};
        seen.set(id,value);
        return value;
      }
      function lesson(memory,c) {
        const hints = c.errors.map(e=>[...memory,e]);
        return hints.sort((a,b)=>options(a).kept.length-options(b).kept.length)[0];
      }
      for (const [j,role] of keys.entries()) {
        const seed = openings.find(r => r.id===["opening",i,role].join("/")).answer;
        const first = candidates.find(c=>c.a+c.b===(flip?swap(seed):seed));
        const state = lesson([],first);
        let active = new Map([[state.join(""),1]]), wins = 0;
        for (let t=0;t<3;t++) {
          const next = new Map();
          for (const [id,p] of active) {
            const memory = [...id].map(Number);
            const {kept,w} = options(memory);
            for (const c of kept) {
              const q = p*c.w/w;
              if (!c.errors.length) { wins += q; continue; }
              const key = lesson(memory,c).sort().join("");
              next.set(key,(next.get(key)||0)+q);
            }
          }
          const [num,den]=report.answer[mode].cases[i*6+j][t].split("/").map(Number);
          if (!(Math.abs(wins-num/den)<1e-12 &&
                Math.abs(wins+[...next.values()].reduce((x,y)=>x+y,0)-1)<1e-12))
            throw new Error([mode,i,j,t,wins,num/den].join(" "));
          checks++;
          active = next;
        }
      }
    }
  }
  return checks;
}

const inputs = [
  readLog("034", "b8e25cbb7c03678274ff54342493bcf794c9572be65518bc4618b3e563b65e42"),
  readLog("036", "5a64b61fcca896ffc8b83f0dae17371e6aa9e1295eddd753d0262a85be176fe0")
];
const result = evaluate(...inputs);
const verified = audit(...inputs, result);
check(verified === 648, "incomplete forward check");
const score = ([n,d]) => (Number(n)/Number(d)).toFixed(4);
for (const [mode, value] of Object.entries(result.answer)) {
  console.error(mode, value.curve.map(score), Object.values(value.domains).map(score));
}

function emitLean() {
  const archive = rows(inputs[0],inputs[1],layouts.map(l => catalog(l,false)));
  const clause = c => "⟨'" + c[0] + "'," + c[1] + "," + c[2] + "⟩";
  const rule = c => "(" + clause(c) + "," + clause(c.slice(3)) + ")";
  const list = xs => "[" + xs.join(",\n  ") + "]";
  const batches = layouts.map((l,i) => {
    const axes = [...l].map(k => "Link." + "xyz"[k]).join(",");
    const trials = archive.filter(r => r.i===i).map(r => "(" + rule(r.start) + "," + rule(r.final) + ")");
    return "⟨⟨" + axes + "⟩," + list(trials) + "⟩";
  });
  console.log("import Search\nopen Discovery Search\nset_option maxRecDepth 4096");
  console.log("def inputs : List Batch := " + list(batches));
  const strategies = {uniform:"uniform",all:"allFinal",learned:"learned",
                      flipUniform:"inverted",flipFrozen:"frozen",flipMapped:"mapped"};
  for (const [mode, strategy] of Object.entries(strategies)) {
    const v = result.answer[mode];
    const entries = v.cases.map(ps => list(ps.map(p => "(" + p.replace("/",",") + ")")));
    console.log("def ref_" + mode + " : List (List Q) := " + list(entries));
    console.log("theorem check_" + mode + " : agrees (replay inputs ." +
      strategy + ") ref_" + mode + " = true := by native_decide");
    console.log("theorem total_" + mode + " : equalsQ (atThree ref_" +
      mode + ") (" + v.curve[2].join(",") + ") = true := by native_decide");
  }
  console.log("theorem primary : beats ref_learned ref_uniform = true := by native_decide");
  console.log("theorem recovery : agrees ref_learned ref_flipMapped = true := by native_decide");
  console.log("theorem symmetry : agrees ref_uniform ref_flipUniform = true := by native_decide");
}

// Change every held-out repair. None of the 729 candidate weights may change.
const archive = rows(inputs[0],inputs[1],layouts.map(l => catalog(l,false)));
for (const domain of domains) {
  const altered = archive.map(r => r.domain === domain ? {...r,final:"X11X11",won:true} : r);
  for (const mode of ["learned","all"]) {
    const base = weights(archive,domain,mode), test = weights(altered,domain,mode);
    check(programs.every(c => base(c) === test(c)), "held-out leakage");
  }
}
if (process.argv[2] === "--lean") emitLean();
else console.log(JSON.stringify({verified, ...result}, (_,v) => typeof v === "bigint" ? String(v) : v, 2));
