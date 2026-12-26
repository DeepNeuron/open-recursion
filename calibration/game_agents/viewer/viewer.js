"use strict";
const byId = id => document.getElementById(id);
const {episodes, names} = JSON.parse(byId("data").textContent);
const label = i => names[i].toLowerCase().replaceAll("_", " ").replace(/^./, c => c.toUpperCase());
const number = n => n.toLocaleString("en-US", {maximumFractionDigits: 3});
const put = (id, value) => { byId(id).textContent = value; };
function element(tag, text, parent) {
  const item = document.createElement(tag);
  item.textContent = text;
  parent.append(item);
  return item;
}

const canvas = byId("map");
const ctx = canvas.getContext("2d");
const arrows = ["↑", "→", "↓", "←"];
const terrain = {"·":"#446c4a", "♣":"#3b6648", "≈":"#1e637d", "░":"#bda36d",
                 "S":"#52616c", "♨":"#b94625", " ":"#111d24"};

// The grid is a drawing of the recorded observation, not a second game engine.
function tile(symbol, x, y) {
  ctx.save();
  ctx.translate(x * 32, y * 32);
  function box(color, a, b, w, h) {
    ctx.fillStyle = color;
    ctx.fillRect(a, b, w, h);
  }
  const direction = arrows.indexOf(symbol);
  box(terrain[symbol] || (direction >= 0 ? "#446c4a" : "#25383c"), 0, 0, 32, 32);
  const d = (x * 11 + y * 7) % 10;
  if (symbol === "♣") {
    box("#254a3b", 5, 24, 22, 5);
    box("#b2814b", 13, 19, 6, 9);
    box("#1c4637", 3, 11, 26, 11);
    box("#1c4637", 8, 6, 16, 19);
    box("#279565", 6, 9, 20, 10);
    box("#279565", 10, 4, 12, 16);
    box("#60c482", 10, 4, 10, 4);
    box("#60c482", 6, 9, 6, 4);
    box("#46ab6a", 16, 11, 7, 4);
  } else if (symbol === "≈" || symbol === "♨") {
    const water = symbol === "≈";
    box(water ? "#3787a6" : "#ee762c", 0, 6 + d, 32, 4);
    box(water ? "#71c5d5" : "#ffbc58", d + 3, 4 + d, 10, 3);
    box(water ? "#3091a6" : "#ec652c", 14 - d, 23, 16, 3);
  } else if (symbol === "·" || symbol === "░") {
    const grass = symbol === "·";
    box(grass ? "#537e52" : "#d4bb84", 4 + d, 9, 3, 4);
    box(grass ? "#537e52" : "#d4bb84", 9 + d, 7, 3, 5);
    box(grass ? "#375f42" : "#a1895b", 22 - d, 20 + d, 5, 2);
  } else if (symbol === "S") {
    box("#75818c", 3, 9, 23, 16);
    box("#919fa3", 8, 5, 19, 11);
    box("#b1c0be", 8, 5, 11, 4);
    box("#465261", 6, 24, 23, 4);
  } else if (direction >= 0) {
    box("#21342c", 1, 1, 30, 30);
    box("#ffd577", 3, 3, 26, 26);
    ctx.translate(16, 16);
    ctx.rotate(direction * Math.PI / 2);
    box("#283327", -2, -8, 4, 17);
    for (let i = 0; i < 4; i++) box("#283327", -2 - i*2, -9 + i*2, 4 + i*4, 2);
  } else {
    ctx.font = "bold 21px monospace";
    ctx.fillStyle = "#f8f4d6";
    ctx.textAlign = "center";
    ctx.fillText(symbol, 16, 23);
  }
  ctx.restore();
  ctx.save();
  ctx.translate(x * 32, y * 32);
  box("#09141b20", 0, 0, 32, 1);
  box("#09141b20", 0, 0, 1, 32);
  ctx.restore();
}

let episode, step, timer, raw = false, inspected = 0;
function draw(frame) {
  const lines = frame.glyphs.split("\n\n")[0].split("\n").map(line => Array.from(line));
  const available = lines.length === 9 && lines.every(line => line.length === 11);
  canvas.hidden = raw || !available;
  byId("view").disabled = !available;
  put("view", raw ? "Show map" : "Show glyphs");
  byId("glyphs").hidden = !canvas.hidden;
  put("glyphs", frame.glyphs || "No glyph observation recorded for this step.");
  if (!canvas.hidden) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    lines.forEach((row, y) => row.forEach((symbol, x) => tile(symbol, x, y)));
  }
}

function inspect(i) {
  inspected = i;
  const at = episode.first[i];
  put("inspected", label(i) + (at === undefined ? " · locked" : " · step " + at));
  cells.forEach((cell, j) => cell.classList.toggle("selected", j === i));
}
const cells = names.map((_, i) => {
  const cell = element("button", "", byId("grid"));
  cell.onclick = () => {
    if (episode.first[i] !== undefined) jump(episode.first[i]);
    inspect(i);
  };
  cell.onfocus = () => inspect(i);
  return cell;
});

function pause() {
  clearInterval(timer);
  timer = null;
  put("play", "Play");
}
function togglePlay() {
  if (timer) return pause();
  if (!episode.steps) return;
  if (step === episode.steps) show(0);
  put("play", "Pause");
  timer = setInterval(() => show(step + 1), 500 / parseFloat(byId("speed").value));
}
function jump(n) {
  pause();
  show(n);
}
function show(n) {
  step = Math.min(episode.steps, Math.max(0, n));
  const f = episode.frames[step];
  const last = step === episode.steps;
  if (last) pause();
  byId("seek").value = step;
  byId("back").disabled = byId("reset").disabled = step === 0;
  byId("next").disabled = last;
  byId("play").disabled = byId("seek").disabled = episode.steps === 0;
  draw(f || {glyphs: ""});
  const location = f?.glyphs.match(/Floor: \d+ \(([^)]+)\)/)?.[1];
  put("floor", f ? "Floor " + f.floor + (location ? " · " + location : "") : "No frame");
  put("step", "Step " + step + " / " + episode.steps);
  put("action", f ? f.action : "FAILED");
  put("count", (f?.count || 0) + " / " + names.length);
  put("reward", number(last ? episode.score.reward : f.reward));
  put("delta", number(f?.delta || 0));
  put("calls", last ? episode.calls : f.calls);
  put("tokens", number(last ? episode.tokens : f.tokens));
  cells.forEach((cell, i) => {
    const at = episode.first[i];
    cell.classList.toggle("earned", at <= step);
    cell.classList.toggle("future", at > step);
    cell.title = label(i) + (at === undefined ? " · locked" : " · step " + at);
    cell.setAttribute("aria-label", cell.title);
  });
  inspect(f?.new[0] ?? inspected);
  for (const button of byId("unlocks").querySelectorAll("button")) {
    const at = Number(button.dataset.at);
    button.classList.toggle("future", at > step);
    button.lastChild.textContent = (at > step ? "Jump to " : "Unlocked · ") + "step " + at;
  }
  byId("recent").replaceChildren();
  episode.frames.slice(Math.max(0, step - 3), step + 1).forEach(frame =>
    element("span", frame.action, byId("recent")));
}

function select(index) {
  episode = episodes[index];
  byId("episode").selectedIndex = index;
  byId("seek").max = episode.steps;
  Array.from(byId("rows").rows).forEach((row, i) => row.classList.toggle("selected", i === index));
  const achievements = Object.entries(episode.first).sort((a,b) => a[1] - b[1]);
  inspected = Number(achievements[0]?.[0] || 0);
  byId("unlocks").replaceChildren();
  if (!achievements.length) {
    element("div", "No recorded unlocks", byId("unlocks")).className = "empty";
  }
  for (const [i, at] of achievements) {
    const button = element("button", "", byId("unlocks"));
    button.dataset.at = at;
    element("b", label(i), button);
    element("span", "", button);
    button.onclick = () => { jump(at); inspect(Number(i)); };
  }
  put("note", (episode.score.failed ? "Failed attempt · " + episode.score.stop + ". " : "") +
    (episode.label === "Random baseline" ? "Uniform random actions. No model calls." :
      "Scripted actions and synthetic token counts. No model ran.") +
    " Gold flags mark later unlocks. Green flags have already been earned.");
  jump(0);
}

const distinct = new Set();
let failures = 0;
episodes.forEach((e, index) => {
  element("option", "Seed " + e.seed + " · " + e.label, byId("episode"));
  const row = element("tr", "", byId("rows"));
  const button = element("button", e.label, element("td", "", row));
  button.onclick = () => { select(index); byId("episode").focus(); };
  const s = e.score;
  if (s.failed) failures++;
  s.ids.forEach(i => distinct.add(i));
  for (const value of [e.seed, e.steps, s.unique, number(s.reward), s.floor,
    s.boss_defeated ? "Defeated" : s.boss_damaged ? "Damaged" : "—", e.errors, s.stop]) {
    element("td", value, row);
  }
});
function plural(n, word) {
  return n + " " + word + (n === 1 ? "" : "s");
}
put("totals", plural(episodes.length, "episode") + " · " + plural(distinct.size, "distinct flag") +
    " across all episodes · " + plural(failures, "failed attempt"));
byId("episode").onchange = e => select(e.target.selectedIndex);
byId("view").onclick = () => { raw = !raw; show(step); };
byId("play").onclick = togglePlay;
byId("reset").onclick = () => jump(0);
byId("back").onclick = () => jump(step - 1);
byId("next").onclick = () => jump(step + 1);
byId("seek").oninput = e => jump(Number(e.target.value));
byId("speed").onchange = () => { if (timer) { pause(); togglePlay(); } };
document.addEventListener("keydown", e => {
  if (e.target !== document.body || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === "ArrowLeft") jump(step - 1);
  else if (e.key === "ArrowRight") jump(step + 1);
  else if (e.key === " ") togglePlay();
  else return;
  e.preventDefault();
});
select(0);
// Reveal controls only after the first map and dashboard have rendered.
byId("picker").hidden = false;
byId("interactive").hidden = false;
byId("preview").hidden = true;
