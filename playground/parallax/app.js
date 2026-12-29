'use strict';

const {cases, sources, provenance} = PARALLAX;
const byId = id => document.getElementById(id);
const types = {
  statement: 'Account', gap: 'Unresolved', reference: 'Reference',
  record: 'Document', check: 'Assessment'
};
const make = (tag, text, cls) => {
  const element = document.createElement(tag);
  if (cls) element.className = cls;
  if (text) element.textContent = text;
  return element;
};
const button = (text, click, cls) => {
  const b = make('button', text, cls);
  b.onclick = click;
  return b;
};
const press = (b, active) => b.setAttribute('aria-pressed', active);
const small = matchMedia('(max-width:810px)');
const stacked = matchMedia('(max-width:1130px)');
let trail, selected, records, listing = false;

function upstream(id) {
  const seen = new Set([id]);
  for (const key of seen) {
    for (const [from, to] of trail.edges) if (to === key) seen.add(from);
  }
  return seen;
}

function navigate(item, id) {
  const hash = '#' + item.id + '/' + id;
  if (location.hash !== hash) history.pushState(null, '', hash);
  route();
}

function inspect(id) {
  navigate(trail, id);
  if (stacked.matches) byId('detail').focus();
  else byId('node-' + id).focus({preventScroll: true});
}

function card(node) {
  const b = button('', () => inspect(node.id), 'node ' + node.kind);
  b.id = 'node-' + node.id;
  b.style.left = (16 + 34 * node.at[0]) + '%';
  b.style.top = (18 + 32 * node.at[1]) + '%';
  b.append(make('small', types[node.kind]), make('b', node.label),
    make('time', sources[node.source].date));
  press(b, node.id === selected.id);
  if (listing) {
    for (const [from, to, relation] of trail.edges) {
      if (to === node.id) b.append(make('span', records.get(from).label + ' → ' + relation, 'inputs'));
    }
  }
  return b;
}

function renderMap() {
  const keep = byId('trace').checked ? upstream(selected.id) : new Set(records.keys());
  const visible = trail.nodes.filter(n => keep.has(n.id));
  document.querySelector('.map').classList.toggle('listing', listing);
  press(byId('graph'), !listing);
  press(byId('list'), listing);
  byId('nodes').replaceChildren(...visible.map(card));
  const count = new Set(visible.map(n => n.source)).size;
  byId('count').textContent = visible.length + ' of ' + records.size + ' entries · ' +
    count + (count === 1 ? ' document' : ' documents');
  draw();
}

function draw() {
  const wires = byId('wires');
  wires.replaceChildren();
  if (!trail || byId('atlas').hidden || listing) return;
  const parent = byId('layout').getBoundingClientRect();
  const box = el => {
    const b = el.getBoundingClientRect();
    const x = b.left - parent.left, y = b.top - parent.top;
    return {x, y, right:x+b.width, bottom:y+b.height, cx:x+b.width/2, cy:y+b.height/2};
  };
  const svg = (tag, attrs) => {
    const n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [name, value] of Object.entries(attrs)) n.setAttribute(name, value);
    return n;
  };
  trail.edges.forEach(([from, to, relation], i) => {
    const start = byId('node-' + from), end = byId('node-' + to);
    if (!start || !end) return;
    const a = box(start), b = box(end);
    const gap = records.get(from).kind === 'gap' || records.get(to).kind === 'gap';
    const active = [from, to].includes(selected.id);
    const color = gap ? '#eab272' : active ? '#72e3c9' : '#8199b2';
    let d, arrow;
    if (small.matches) {
      const lane = 10 + (i % 5) * 9;
      const x = b.x - 2, y = b.cy + (i % 3 - 1) * 11;
      d = 'M ' + a.x + ' ' + (a.cy - 6) + ' H ' + lane + ' V ' + y + ' H ' + (x - 5);
      arrow = 'M ' + x + ' ' + y + ' l -8 -4 v 8 Z';
    } else if (Math.abs(a.cx - b.cx) < 1) {
      const sign = a.cy < b.cy ? 1 : -1;
      const y = sign > 0 ? b.y - 3 : b.bottom + 3;
      d = 'M ' + a.cx + ' ' + (sign > 0 ? a.bottom : a.y) + ' V ' + (y - sign * 5);
      arrow = 'M ' + b.cx + ' ' + y + ' l -5 ' + (-9 * sign) + ' h 10 Z';
    } else {
      const mid = (a.right + b.x) / 2;
      const y = b.cy + Math.sign(a.cy - b.cy) * 15;
      const startY = a.cy + Math.sign(b.cy - a.cy) * 15;
      d = 'M ' + a.right + ' ' + startY + ' C ' + mid + ' ' + startY + ' ' +
        mid + ' ' + y + ' ' + (b.x - 9) + ' ' + y;
      arrow = 'M ' + (b.x - 3) + ' ' + y + ' l -9 -5 v 10 Z';
    }
    const line = svg('path', {d, fill:'none', stroke:color, 'stroke-width':active ? 2.3 : 1.6,
      'stroke-dasharray':gap ? '5 4' : 'none', 'data-relation':relation});
    wires.append(line, svg('path', {d:arrow, fill:color}));
  });
}

function renderDetails() {
  const doc = sources[selected.source];
  byId('meta').className = selected.kind;
  byId('meta').textContent = types[selected.kind] + ' / ' + doc.date;
  byId('title').textContent = selected.label;
  byId('detailText').textContent = selected.detail;
  byId('limit').textContent = selected.limit;
  byId('source').href = doc.url;
  byId('source').textContent = doc.title;
  byId('locator').textContent = selected.locator;
  const links = byId('links');
  links.replaceChildren();
  for (const incoming of [true, false]) {
    const edges = trail.edges.filter(edge => edge[incoming ? 1 : 0] === selected.id);
    if (!edges.length) continue;
    links.append(make('h3', incoming ? 'Inputs' : 'Follow the record', 'links-title'));
    for (const [from, to, relation] of edges) {
      const neighbor = records.get(incoming ? from : to);
      const link = button(neighbor.label, () => inspect(neighbor.id), 'link');
      link.append(make('span', relation));
      links.append(link);
    }
  }
}

function render() {
  const [caseId, nodeId] = location.hash.slice(1).split('/');
  const current = cases.find(item => item.id === caseId) || cases[0];
  if (trail !== current) byId('trace').checked = false;
  trail = current;
  records = new Map(trail.nodes.map(n => [n.id, n]));
  selected = records.get(nodeId) || records.get(trail.focus);
  [...byId('cases').children].forEach((b, i) => press(b, cases[i] === trail));
  for (const key of ['question','claim','reading','next']) byId(key).textContent = trail[key];
  byId('context').hidden = trail.id !== 'program';
  renderMap();
  renderDetails();
}

cases.forEach((item, i) => {
  const b = button(item.name, () => navigate(item, item.focus));
  b.prepend(make('span', String(i+1).padStart(2, '0')));
  byId('cases').append(b);
});
byId('graph').onclick = () => { listing = false; renderMap(); };
byId('list').onclick = () => { listing = true; renderMap(); };
byId('trace').onchange = renderMap;
byId('about').onclick = () => document.querySelector('dialog').showModal();
byId('history').href = byId('assessment').href = sources.history.url;
byId('back').onclick = () => byId('node-' + selected.id).focus();
byId('save').onclick = () => {
  const ids = new Set(trail.nodes.map(n => n.source));
  if (trail.id === 'program') ids.add('history');
  const docs = Object.fromEntries([...ids].map(k => [k, sources[k]]));
  const payload = {provenance, sources:docs, edgeFields:['from','to','relation'], trail};
  if (trail.id === 'program') payload.context = byId('context').innerText.trim();
  const blob = new Blob([JSON.stringify(payload, null, 2)], {type:'application/json'});
  const a = make('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'parallax-' + trail.id + '.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
};

new ResizeObserver(draw).observe(byId('layout'));
