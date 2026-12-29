'use strict';

const {rounds, score, clock, posterior} = Prediction;
const session = rounds.map(() => ({estimates:[50, 50, 50], revealed:false, chance:50}));
let roundIndex = 0;
const paths = Array.from(byId('paths').children);

function renderRanking(r, revealed) {
  const graph = cases.find(c => c.id === r.id);
  const target = graph.nodes.find(n => n.id === r.target);
  const ranking = Prediction.rank(cases, r.id, r.target);
  byId('modelTarget').textContent = 'Potential inputs to ' + target.label +
    ' · Target type ' + types[target.kind].toLowerCase();
  byId('ranking').replaceChildren();
  ranking.forEach(row => {
    const position = 1 + ranking.filter(other => other.weight > row.weight).length;
    const line = make('div', null, 'rank');
    line.append(make('b', '#' + position + '  ' + row.label));
    const label = row.seen ? row.linked + ' of ' + row.seen + ' pairs linked' : 'No examples';
    line.append(make('span', label));
    if (revealed) {
      const linked = graph.edges.some(([a,b]) => a === row.id && b === r.target);
      line.append(make('span', linked ? 'Recorded' : 'Unlisted', linked ? 'recorded' : ''));
    }
    byId('ranking').append(line);
  });
}

function drawRound() {
  const r = rounds[roundIndex], entry = session[roundIndex];
  [...byId('rounds').children].forEach((b,i) => press(b, i === roundIndex));
  renderRanking(r, entry.revealed);
  byId('roundTag').textContent = 'Case 0' + (roundIndex + 1) + ' / Candidate links';
  byId('prompt').textContent = r.question;
  byId('brief').textContent = r.brief;
  byId('target').textContent = r.label;
  byId('when').textContent = r.date;
  byId('before').hidden = entry.revealed;
  byId('after').hidden = !entry.revealed;
  byId('candidates').replaceChildren();
  byId('explanations').replaceChildren();
  r.candidates.forEach(([name, claim, outcome, reason], i) => {
    const card = make('div', '', 'candidate');
    const input = make('input');
    input.type = 'range';
    input.id = 'link-' + i;
    input.value = entry.estimates[i];
    input.disabled = entry.revealed;
    const title = make('label', name);
    title.htmlFor = input.id;
    const desc = make('p', claim);
    desc.id = 'desc-' + i;
    input.setAttribute('aria-describedby', desc.id);
    const value = make('output');
    title.append(value);
    const verdict = outcome === null ? 'Open' : outcome === 1 ? 'Yes' : 'No';
    const color = entry.revealed ? {Open:'var(--gold)',Yes:'var(--mint)',No:'#ffa39a'}[verdict] : 'var(--sky)';
    paths[i].style.stroke = color;
    card.style.setProperty('--edge', color);
    input.oninput = () => {
      const p = Number(input.value);
      entry.estimates[i] = p;
      input.setAttribute('aria-valuetext', p + '%');
      value.textContent = p + '%' + (entry.revealed ? ' · ' + verdict : '');
      paths[i].style.strokeWidth = entry.revealed ? 2 : 1 + p / 32;
      paths[i].style.opacity = entry.revealed ? 1 : 0.32 + p / 150;
      paths[i].style.strokeDasharray = entry.revealed && outcome === 1 ? 'none' : '5 5';
    };
    input.oninput();
    card.append(title, desc, input);
    byId('candidates').append(card);
    if (entry.revealed) {
      const line = make('p');
      const key = make('b', verdict + ' · ');
      key.style.color = color;
      line.append(key, reason);
      byId('explanations').append(line);
    }
  });
  if (entry.revealed) {
    const result = score(r, entry.estimates);
    byId('score').textContent = result.count ? 'Brier score ' + result.brier.toFixed(3) : 'No resolved links';
    byId('coverage').textContent = result.count + ' of ' + r.candidates.length +
      ' links scored. Lower is better. A 50% baseline scores 0.250.';
    byId('citation').textContent = sources[r.source].title;
    byId('citation').href = sources[r.source].url;
    byId('passage').textContent = r.locator;
    byId('inspect').href = '#' + r.id + '/' + r.target;
  }
  byId('futureText').textContent = r.future;
  byId('futureP').value = entry.chance;
  byId('futureP').oninput();
}

function route() {
  const [key, id] = location.hash.slice(1).split('/');
  const mode = cases.some(c => c.id === key) ? 'atlas' :
    ['physics','ai','predict','field','observers','standing','timeline','exchange','converge','planner'].includes(key) ? key : 'council';
  const changed = byId(mode).hidden;
  for (const pane of document.querySelectorAll('.pane')) {
    pane.hidden = pane.id !== mode;
    const link = byId('mode-' + pane.id);
    if (pane.hidden) link.removeAttribute('aria-current');
    else link.setAttribute('aria-current', 'page');
  }
  if (mode === 'atlas') render();
  if (mode === 'predict') {
    roundIndex = Math.max(0, rounds.findIndex(r => r.id === id));
    drawRound();
  }
  if (changed) scrollTo(0, 0);
}

rounds.forEach((round, i) => {
  const b = button(cases.find(c => c.id === round.id).name, () => {
    location.hash = 'predict/' + round.id;
  });
  b.prepend(make('span', '0' + (i+1)));
  byId('rounds').append(b);
});
byId('reveal').onclick = () => {
  session[roundIndex].revealed = true;
  drawRound();
  byId('score').tabIndex = -1;
  byId('score').focus();
};
byId('retry').onclick = () => {
  Object.assign(session[roundIndex], {revealed:false, estimates:[50,50,50]});
  drawRound();
  byId('link-0').focus();
};
byId('advance').onclick = () => {
  const next = (roundIndex + 1) % rounds.length;
  location.hash = 'predict/' + rounds[next].id;
  byId('rounds').children[next].focus();
  byId('rounds').scrollIntoView({block:'start'});
};

const horizon = 365 * 86400000;
byId('deadline').textContent = 'Window · First public release within 365 days after export. This forecast is separate from the replay.';
byId('futureP').oninput = () => {
  session[roundIndex].chance = Number(byId('futureP').value);
  byId('chance').textContent = byId('futureP').value + '%';
};
byId('download').onclick = () => {
  const r = rounds[roundIndex], now = Date.now();
  const forecast = {
    format:'PARALLAX-002/forecast-v1', case:r.id, relatedNode:r.target, event:r.future,
    probability:session[roundIndex].chance / 100,
    afterUTC:new Date(now).toISOString(), throughUTC:new Date(now + horizon).toISOString(),
    resolution:'First public release in the window. Require an explicit, dated citation meeting every condition. Missing information stays unresolved.',
    status:'unresolved', timestampSource:'local device, unauthenticated', citation:null
  };
  const a = make('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(forecast, null, 2)], {type:'application/json'}));
  a.download = 'parallax-forecast-' + r.id + '.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
};

byId('height').oninput = () => {
  const h = 10 ** Number(byId('height').value);
  const rate = clock(h);
  const height = h < 1 ? Number((h*1000).toPrecision(3)) + ' mm' : Number(h.toPrecision(3)) + ' m';
  byId('height').setAttribute('aria-valuetext', height);
  byId('distance').textContent = height;
  byId('offset').textContent = '+' + Number((rate * 86400 * 1e12).toPrecision(3)) + ' ps per day';
  byId('fraction').textContent = 'The upper clock gains time. Fractional rate difference ≈ ' + rate.toExponential(2) + '.';
};
byId('share').oninput = () => {
  const q = Number(byId('share').value) / 100;
  byId('q').textContent = byId('share').value + '%';
  byId('sharedLine').style.opacity = q;
  byId('privateLine').style.opacity = 1 - q;
  byId('posterior').textContent = (100 * posterior(q)).toFixed(2) + '%';
};
byId('angle').oninput = () => {
  const degrees = Number(byId('angle').value);
  byId('degrees').textContent = degrees + '°';
  byId('apparent').textContent = Prediction.apparent(degrees).toFixed(2) + ' c';
};
byId('angle').oninput();
byId('height').oninput();
byId('share').oninput();
addEventListener('hashchange', route);
route();
