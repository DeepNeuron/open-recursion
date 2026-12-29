'use strict';

// Reuse the atlas DOM helpers. The synthetic state never writes to PARALLAX.
(() => {
  const F = Field;
  const lenses = {
    unknown: ['Unspecified', 'Separate what a source could emit from what a reviewer can inspect. Identity remains unassigned.'],
    rsi: ['RSI · recursive improvement', 'Could one institution inspect the sequence of system revisions while the other received only the last performance claim?'],
    agpi: ['AGPI · physics intelligence', 'Could an authorized lab compare the predicted physical trace to original sensor data before reading the interpretation?'],
    asi: ['ASI · superintelligence', 'If reviewers cannot reproduce the reasoning, which externally witnessed observations and independent checks would remain available?'],
    nhi: ['NHI · nonhuman intelligence', 'Can independent observers verify a physical trace without assuming agency or origin? Treat direct source access as a counterfactual.']
  };
  const samples = {
    loss: F.start,
    silence: {a:'any', b:'any', lineage:'any', reportA:'withheld', reportB:'withheld'},
    copy: {a:'raw', b:'raw', lineage:'copy', reportA:'clear', reportB:'clear'},
    audit: {a:'direct', b:'raw', lineage:'separate', reportA:'clear', reportB:'clear'}
  };
  const ids = {sourceLog:'sourceLog', a:'accessA', b:'accessB', lineage:'route', reportA:'reportA', reportB:'reportB'};
  const value = id => byId(id).value;
  const config = () => ({
    ...Object.fromEntries(Object.entries(ids).map(([k,id]) => [k,value(id)])),
    prior:{key:value('priorCheck'), outcome:value('priorValue')}
  });
  const names = Object.fromEntries(F.models.map(m => [m.id,m.name]));
  const labels = entries => Object.fromEntries(Object.entries(entries).map(([k,v]) => [k,v[0]]));
  function fill(id, items) {
    byId(id).replaceChildren(...Object.entries(items).map(([k,v]) => new Option(v,k)));
  }
  fill('lens',labels(lenses));
  fill('route',F.lineage);
  fill('sourceLog',F.sourceLog);
  for (const path of ['A','B']) {
    fill('access' + path,F.access);
    fill('report' + path,F.reports);
  }
  fill('probe',labels(F.checks));
  fill('priorCheck',labels(F.checks));
  function clearPrior() {
    fill('priorValue',{any:'Unresolved',...F.checks[value('priorCheck')][1]});
    byId('priorValue').value = 'any';
    byId('priorNote').textContent = F.checks[value('priorCheck')][2];
  }
  byId('priorCheck').onchange = () => { clearPrior(); refresh(); };
  fill('firstModel',names);
  fill('secondModel',names);
  byId('secondModel').value = 'pause';

  let snapshot = null;
  const joint = (rows,key,map) => F.unique(rows.map(row => map?.[row[key]] ?? row[key])).join(' / ');
  const subset = (rows,id) => rows.filter(row => row.id === id);
  function table(host, headings, data) {
    const grid = make('table'), head = grid.createTHead().insertRow();
    for (const title of headings) {
      const th = make('th',title);
      th.scope = 'col';
      head.append(th);
    }
    const body = grid.createTBody();
    for (const row of data) {
      const tr = body.insertRow();
      row.forEach((v,i) => {
        const cell = make(i ? 'td' : 'th', v);
        cell.dataset.heading = headings[i];
        if (!i) cell.scope = 'row';
        tr.append(cell);
      });
    }
    byId(host).replaceChildren(grid);
  }

  function printMap(rows) {
    const id = value('isolate');
    const focus = id === 'all' ? rows : subset(rows,id);
    const panel = byId('transport');
    panel.replaceChildren();
    if (!focus.length) {
      byId('modelNote').textContent = '';
      return;
    }
    for (const side of ['A','B']) {
      const lane = make('div',null,'lane');
      const steps = [
        ['Source', 'emission', F.readings],
        ['Path ' + side,'arrival' + side, {...F.readings,copy:'Reuse A'}],
        ['Capture ' + side, 'raw' + side, F.readings],
        ['Access ' + side,'view' + side],
        ['Report ' + side, 'report' + side, F.reports]
      ];
      for (const [name,key,map] of steps) {
        const box = make('div',null,'stage');
        box.append(make('h3',name), make('b',joint(focus,key,map)));
        if (F.unique(focus.map(row => row[key])).length > 1 ||
            (key.startsWith('view') && F.unique(focus.map(row => row['audit' + side])).length > 1)) box.classList.add('many');
        if (key.startsWith('view')) box.append(make('small',joint(focus,'audit' + side,F.log)));
        lane.append(box);
      }
      panel.append(lane);
    }
    const selectedModel = F.models.find(m => m.id === id);
    byId('modelNote').textContent = selectedModel ? selectedModel.description :
      'A routine pause and deliberate reduction produce the same stipulated physical readings. Changing the intelligence label cannot resolve this ambiguity.';
  }

  function refresh() {
    const cfg = config(), rows = F.analyze(cfg);
    byId('prior').querySelector('summary').textContent = cfg.prior.outcome === 'any' ?
      'Condition on one additional observation' :
      F.checks[cfg.prior.key][0] + ' · ' + F.checks[cfg.prior.key][1][cfg.prior.outcome];
    const live = F.models.filter(m => subset(rows,m.id).length);
    byId('lensNote').textContent = lenses[value('lens')][1];
    const prev = value('isolate');
    fill('isolate',{all:'All compatible', ...Object.fromEntries(live.map(m => [m.id,m.name]))});
    if (live.some(m => m.id === prev)) byId('isolate').value = prev;
    byId('survive').textContent = live.length + ' / ' + F.models.length + ' mechanisms · ' + rows.length + ' paths';
    printMap(rows);
    let message = 'No path matches. Check the access assumptions or consider a missing mechanism. No winner is selected.';
    if (rows.length) {
      const same = rows.filter(r => r.lineage === 'copy');
      message = same.length === rows.length ? 'Both institutions rely on one acquisition. A second report adds no new sensor reading.' :
        same.length ? 'Both shared and separate acquisitions fit. Agreement cannot resolve the lineage.' :
        'Only separate acquisitions fit these assumptions. They could still share calibration errors.';
      if (cfg.reportA === 'withheld' && cfg.reportB === 'withheld') {
        message = 'Under these rules, silence at both institutions implies closed access. Silence alone cannot identify the source.';
      }
    }
    byId('inference').textContent = message;
    const beforeReports = F.enumerate(cfg);
    table('hypotheses',['Mechanism','Emitted','Capture A','Record B','Infrared','Status'],F.models.map(m => {
      const all = subset(beforeReports,m.id);
      const fits = subset(rows,m.id);
      return [m.name, F.readings[m.emission],joint(all,'rawA',F.readings),
        joint(all,'rawB',F.readings), m.infrared === 'yes' ? 'Excess' : 'No excess',
        fits.length ? 'Compatible' : 'Excluded'];
    }));
    const alternatives = Object.keys(F.checks).map(k => [k,F.predictions(rows,k).guaranteed]);
    const best = Math.max(...alternatives.map(([,n]) => n ?? 0));
    const recommended = alternatives.filter(([,n]) => n === best).map(([k]) => F.checks[k][0]);
    byId('suggest').textContent = best ?
      'Best worst-case reduction · ' + best + ' of ' + live.length + ' ruled out. ' + recommended.join(' or ') + '.' :
      'No single check guarantees a smaller set under these assumptions.';
    const key = value('probe');
    byId('rule').textContent = F.checks[key][2];
    const result = F.predictions(rows,key);
    if (rows.length) {
      table('forecast',['Compatible mechanism','Predicted outcomes for this check'],
        result.matrix.filter(m => m.outcomes.length).map(m => [m.name,m.outcomes.map(x=>F.checks[key][1][x]).join(' / ')]));
    } else byId('forecast').replaceChildren();
    byId('lock').disabled = !rows.length;
    for (const b of document.querySelectorAll('[data-sample]')) {
      press(b,cfg.sourceLog === 'trusted' && Object.entries(samples[b.dataset.sample]).every(([k,v]) => cfg[k] === v) && cfg.prior.outcome === 'any');
    }
  }

  function lock(state) {
    for (const id of [...Object.values(ids),'lens','probe','priorValue','priorCheck']) byId(id).disabled = state;
    for (const b of document.querySelectorAll('[data-sample]')) b.disabled = state;
    byId('lock').hidden = state;
    byId('exportField').disabled = !state;
    byId('unlock').hidden = !state;
    byId('resolve').hidden = !state;
    if (!state) snapshot = null;
  }
  function sample(name) {
    lock(false);
    const preset = {sourceLog:'trusted', ...samples[name]};
    for (const [k,id] of Object.entries(ids)) byId(id).value = preset[k];
    byId('prior').open = false;
    byId('priorCheck').value = 'rawB';
    clearPrior();
    byId('probe').value = name === 'audit' ? 'auditA' : 'rawB';
    byId('isolate').value = 'all';
    refresh();
  }
  for (const b of document.querySelectorAll('[data-sample]')) b.onclick = () => sample(b.dataset.sample);
  for (const id of [...Object.values(ids),'lens','probe','priorValue']) byId(id).onchange = refresh;
  byId('isolate').onchange = () => printMap(F.analyze(config()));
  byId('lock').onclick = () => {
    snapshot = F.freeze(config(),value('lens'),value('probe'),new Date().toISOString());
    lock(true);
    fill('outcome',{any:'Unresolved',...snapshot.outcomeKey});
    byId('outcome').value = 'any';
    byId('outcome').onchange();
    byId('outcome').focus();
  };
  byId('outcome').onchange = () => {
    const survivors = F.match(snapshot.paths,{[snapshot.check]:value('outcome')});
    const remaining = F.unique(survivors.map(r => names[r.id]));
    byId('outcomeNote').textContent = remaining.length ?
      'Still compatible · ' + remaining.join(' · ') :
      'Outside all frozen predictions. Revisit the assumptions or the observation.';
  };
  byId('exportField').onclick = () => {
    const url = URL.createObjectURL(new Blob([JSON.stringify(snapshot,null,2)],{type:'application/json'}));
    const a = make('a');
    a.href = url;
    a.download = 'PARALLAX-003-' + snapshot.check + '.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url),10000);
  };
  byId('unlock').onclick = () => { lock(false); refresh(); };
  function compare() {
    const pair = [value('firstModel'),value('secondModel')];
    const [a,b] = F.orderTest(...pair);
    table('orders',['Mechanism','Capture A','Select then summarize','Summarize then select'],
      [a,b].map((r,i) => [names[pair[i]],F.readings[r.raw],F.reports[r.selectFirst],F.reports[r.compressFirst]]));
    const status = k => a[k] === b[k] ? 'same output' : 'distinct outputs';
    byId('orderNote').textContent = 'Select first · ' + status('selectFirst') +
      '. Summarize first · ' + status('compressFirst') + '. A pooled hit loses its window label.';
  }
  byId('firstModel').onchange = byId('secondModel').onchange = compare;
  byId('word').oninput = () => {
    const word = value('word').trim().toUpperCase();
    try {
      const grouped = [...word].sort().join('');
      const squared = seq => F.spinDistanceSquared(seq).toFixed(6);
      byId('quantum').textContent = word + ' · D² ' + squared(word) +
        '. Same operations grouped ' + grouped + ' · D² ' + squared(grouped) + '.';
    } catch {
      byId('quantum').textContent = 'Enter 1–9 letters A or B.';
    }
  };
  byId('fieldReset').onclick = () => {
    byId('lens').value = 'unknown';
    byId('firstModel').value = 'steady';
    byId('secondModel').value = 'pause';
    byId('word').value = 'ABABABAAB';
    byId('word').oninput();
    compare();
    sample('loss');
  };
  byId('fieldReset').onclick();
})();
