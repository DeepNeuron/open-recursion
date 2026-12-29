'use strict';

(() => {
  const O = ObserverLab, F = Field, el = byId;
  const value = id => el(id).value;
  const options = (id,items) => el(id).replaceChildren(
    ...Object.entries(items).map(([k,v]) => new Option(v,k)));
  const axes = {a:'A access',b:'B access',lineage:'Acquisition',sourceLog:'Decision log'};
  const ids = {a:'accessA',b:'accessB',lineage:'route',sourceLog:'sourceLog'};
  const settings = () => Object.fromEntries(Object.entries(ids).map(([k,id])=>[k,value(id)]));
  const labels = ['Capture','Observer access','Public release'];
  const tags = {gain:'Gained',loss:'Lost',both:'Distinct',neither:'Overlap'};
  let chosen = 14;
  options('axis',axes);
  function highlight(data,index) {
    chosen = index;
    const k = Number(value('inspectStage')), pair = data.pairs[index];
    const root = el('pairReadout');
    root.replaceChildren();
    for (const side of [pair.i,pair.j]) {
      const card = make('div');
      card.append(make('strong',F.models[side].name),
        make('p','Current · '+[...data.before[side][k]].join(' / ')),
        make('p','Alternative · '+[...data.after[side][k]].join(' / ')));
      root.append(card);
    }
    [...el('tiles').children].forEach((b,i)=>press(b,i===index));
  }
  function draw() {
    const s = settings(), axis = value('axis'), target = value('intervention');
    const data = O.compare(s,value('perspective'),axis,target);
    el('scenario').textContent = Object.keys(axes).map(k=>axes[k]+' · '+O.axes[k][s[k]]).join('   /   ');
    const levels = el('levels');
    levels.replaceChildren();
    labels.forEach((label,k)=>{
      const line = make('div');
      line.append(make('b',label));
      for (const part of ['before','after']) {
        const n = data.pairs.filter(p=>p[part][k]).length;
        const track = make('div',null,'track '+part);
        const bar = make('span');
        bar.style.width = (100*n/data.pairs.length)+'%';
        track.append(bar);
        line.append(track,make('strong',n+' / '+data.pairs.length));
      }
      levels.append(line);
    });
    const limits = {
      a:'A can inspect new information only if it exists. Broader permissions may require additional review.',
      b:'B may recover timing or a decision record. Permission alone cannot make an opaque decision verifiable.',
      lineage:'Separate acquisition can check local interference. A shared calibration error could still affect both stations.',
      sourceLog:'A verified directive can distinguish intentions in this model. A misleading or incomplete log violates the assumption.'
    };
    el('trade').textContent = axes[axis]+' · '+O.axes[axis][s[axis]]+' → '+O.axes[axis][target]+'. '+
      (s[axis] === target ? 'Same settings give a control with no change.' : limits[axis]);
    const k = Number(value('inspectStage'));
    const counts = {gain:0,loss:0,both:0,neither:0};
    const tiles = el('tiles');
    tiles.replaceChildren();
    data.pairs.forEach((pair,index)=>{
      const kind = pair.before[k] ? pair.after[k] ? 'both' : 'loss' : pair.after[k] ? 'gain' : 'neither';
      counts[kind]++;
      const b = button('',()=>highlight(data,index),kind);
      const label = F.models[pair.i].name+' vs '+F.models[pair.j].name;
      b.append(make('b',String(index+1).padStart(2,'0')),make('small',tags[kind]));
      b.title = label;
      b.setAttribute('aria-label',label+' · '+tags[kind]);
      tiles.append(b);
    });
    el('pairCounts').textContent = 'Select a pair · '+counts.gain+' gained · '+counts.loss+' lost · '+
      counts.both+' distinct in both · '+counts.neither+' overlap in both';
    highlight(data,chosen);
  }
  function resetAxis() {
    const axis = value('axis');
    options('intervention',O.axes[axis]);
    const defaultValue = {a:'direct',b:'direct',lineage:'separate',sourceLog:'opaque'}[axis];
    el('intervention').value = settings()[axis] === defaultValue ? 'any' : defaultValue;
    draw();
  }
  el('perspective').onchange = () => {
    el('axis').value = value('perspective').toLowerCase();
    resetAxis();
  };
  el('axis').onchange = resetAxis;
  el('intervention').onchange = el('inspectStage').onchange = draw;
  el('perspective').onchange();
  window.addEventListener('hashchange',draw);
  el('goHistory').onclick = e => {e.preventDefault(); el('logbook').focus(); el('logbook').scrollIntoView();};

  // The demo never enters the user's ledger. Dates here are fictional.
  const demo = [
    ['A','Radio',0.8,1,0.6],['A','Radio',0.7,0,0.4],['A','Radio',0.25,0,0.4],
    ['A','Radio',0.9,1,0.75],['A','Radio',0.5,1,null],['A','Radio',0.65,null,null],
    ['A','Infrared',0.2,1,null],['A','Infrared',0.4,0,null],
    ['B','Radio',0.6,1,0.8],['B','Radio',0.4,0,0.7],['B','Radio',0.4,0,0.25],
    ['B','Radio',0.75,1,0.9],['B','Radio',0.5,1,null],['B','Radio',0.55,null,null]
  ].map(([observer,domain,p,y,alt],i)=>{
    const date = '2026-0'+(i%8+1);
    return {observer,domain,p,date:date+'-01',question:domain+' trial '+date+' · Feature above threshold in window two?',
      evidence:observer==='A'?'Time-stamped readings':'Pooled summary',
      alternative:alt === null ? null : {p:alt,change:observer==='A'?'Pooled summary only':'Time-stamped readings'},
      result:y === null ? null : {date:date+'-15',y,source:'Synthetic answer key'}};
  });
  const own = () => value('dataset')==='own';
  let ledger = [], dirty = false;
  const current = () => own() ? ledger : demo;
  const today = () => new Date().toISOString().slice(0,10);
  const status = msg => {el('logStatus').textContent = msg;};
  const fixed = n => n === null ? '—' : n.toFixed(3);
  const pct = n => n === null ? '—' : +(100*n).toFixed(2)+'%';
  function pick(id,items,preferred) {
    const unique = [...new Set(items)];
    el(id).replaceChildren(...unique.map(x=>new Option(x,x)));
    if (unique.includes(preferred)) el(id).value = preferred;
    el(id).disabled = !unique.length;
  }
  function refresh(observer,domain) {
    pick('who',current().map(r=>r.observer),observer);
    pick('discipline',current().filter(r=>r.observer===value('who')).map(r=>r.domain),domain);
    el('assessOwn').hidden = !own() || !ledger.length;
    StandingView.setLedger(ledger);
    el('compareOwn').hidden = el('assessOwn').hidden;
    TimelineView.setLedger(ledger);
    el('swapOwn').hidden = el('assessOwn').hidden;
    ExchangeView.setLedger(ledger);
    el('fileControls').hidden = el('myForms').hidden = !own();
    el('saveLedger').disabled = !ledger.length;
    el('ledgerNote').textContent = own() ?
      'Session only · '+ledger.length+' records. Export before closing or reloading. Import a saved ledger into an empty session. The file is editable and has no authenticated timestamp.' :
      'Fictional forecasts for practice. Change the cutoff to see only what was known by that date. Switch to My ledger to record your own.';
    renderLog();
  }
  function renderLog() {
    if (!value('cutoff') || !el('cutoff').validity.valid) {
      for (const id of ['metrics','trend','comparisonScore','entries','pending']) el(id).replaceChildren();
      el('recordOutcome').hidden = true;
      return;
    }
    const who = value('who'), domain = value('discipline');
    const s = O.stats(current(),who,domain,value('cutoff'));
    const metrics = el('metrics');
    metrics.replaceChildren();
    for (const [name,score,note] of [
      ['Resolved',s.n+' / '+s.history.length,(s.history.length-s.n)+' pending'],
      ['Accuracy',pct(s.accuracy),s.correct+' of '+s.calls+' calls'],
      ['Brier loss',fixed(s.brier),'Lower is better'],
      ['Bias',fixed(s.bias),'Predicted − observed']
    ]) {
      const card = make('div');
      card.append(make('h3',name),make('b',score),make('small',note));
      metrics.append(card);
    }
    const chart = el('trend');
    chart.replaceChildren(make('h3','Cumulative scores by resolution date'));
    for (const point of s.series) {
      const line = make('div'), track = make('div',null,'track before'), bar = make('span');
      bar.style.width = 100*point.brier+'%';
      track.append(bar);
      line.append(make('span',point.date+' · n='+point.n),track,
        make('span',fixed(point.brier)+' loss · '+pct(point.accuracy)+' correct'));
      chart.append(line);
    }
    if (!s.n) chart.append(make('p','No resolved predictions by this date.'));
    el('comparisonScore').textContent = !s.paired ? 'No scored alternatives for this selection.' :
      'Alternative Brier improvement · '+(s.gain>0?'+':'')+fixed(s.gain)+' across '+s.paired+
      ' matched cases. Better on '+s.wins+', worse on '+s.losses+', tied on '+(s.paired-s.wins-s.losses)+'.';
    const entries = el('entries');
    entries.replaceChildren();
    for (const r of s.history) {
      const line = make('details');
      line.append(make('summary',r.date+' · '+pct(r.p)+' · '+r.question+' · '+
        (r.result ? r.result.y ? 'Yes' : 'No' : 'Pending')),make('p','Evidence · '+r.evidence));
      if (r.pattern) line.append(make('p','Pattern · '+r.pattern));
      if (r.access) line.append(make('p',StandingLab.access[r.access]+' · Acquisition '+(r.origin || 'unknown')));
      if (r.result?.check) line.append(make('p','Verification · '+StandingLab.verification[r.result.check]));
      if (r.alternative) {
        line.append(make('p','Alternative · '+pct(r.alternative.p)+' · '+r.alternative.change));
        if (r.alternative.benefit) line.append(make('p','Potential advantage · '+r.alternative.benefit));
        if (r.alternative.risk) line.append(make('p','Potential shortcoming · '+r.alternative.risk));
        if (r.result) line.append(make('p','Brier improvement · '+
          fixed((r.p-r.result.y)**2 - (r.alternative.p-r.result.y)**2)));
      }
      if (r.result) line.append(make('p',r.result.date+' · '+r.result.source+' · Brier loss '+fixed((r.p-r.result.y)**2)));
      entries.append(line);
    }
    const pending = el('pending');
    pending.replaceChildren();
    ledger.forEach((r,i)=>{
      if (!r.result && r.observer===who && r.domain===domain && r.date<=value('cutoff'))
        pending.append(new Option(r.question,i));
    });
    el('recordOutcome').hidden = !pending.length;
  }
  el('who').onchange = () => refresh(value('who'),value('discipline'));
  el('discipline').onchange = el('cutoff').onchange = renderLog;
  el('dataset').onchange = () => {
    el('cutoff').value = own() ? today() : '2026-12-31';
    status('');
    refresh();
  };
  el('dataset').onchange();
  const forecast = el('newPrediction'), outcome = el('recordOutcome');
  function setDates() {
    for (const form of [forecast,outcome]) form.elements.date.value = today();
  }
  setDates();
  function commit(next,r) {
    ledger = next;
    dirty = true;
    el('cutoff').value = [value('cutoff'),r.result?.date || r.date].sort().at(-1);
    refresh(r.observer,r.domain);
    status('Updated in memory. Export your ledger to keep this change.');
  }
  forecast.onsubmit = e => {
    e.preventDefault();
    const {observer,domain,question,evidence,date,p,alt,change,benefit,risk,access,origin,pattern} = Object.fromEntries(new FormData(forecast));
    const r = {observer:observer.trim(),domain:domain.trim(),question:question.trim(),evidence:evidence.trim(),
      date,access,origin:origin.trim(),pattern:pattern.trim(),p:Number(p)/100,result:null,alternative:alt || change.trim() || benefit.trim() || risk.trim() ?
        {p:alt ? Number(alt)/100 : null,change:change.trim(),
          benefit:benefit.trim() || null,risk:risk.trim() || null} : null};
    try {
      commit(O.validate([...ledger,r]),r);
      forecast.reset();
      forecast.elements.date.value = today();
      forecast.elements.observer.value = r.observer;
      forecast.elements.domain.value = r.domain;
    } catch (err) { status(err.message); }
  };
  outcome.onsubmit = e => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(outcome));
    const index = Number(f.pending);
    try {
      const next = O.resolve(ledger,index,{date:f.date,y:Number(f.outcome),source:f.source.trim(),check:f.check});
      outcome.reset();
      outcome.elements.date.value = today();
      commit(next,next[index]);
    } catch (err) { status(err.message); }
  };
  el('saveLedger').onclick = () => {
    const url = URL.createObjectURL(new Blob([JSON.stringify({format:O.format,rows:ledger},null,2)],{type:'application/json'}));
    const a = make('a');
    a.href = url;
    a.download = 'PARALLAX-004-ledger.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),10000);
    dirty = false;
    status('Export requested. Verify the download before leaving.');
  };
  el('openLedger').onclick = () => el('ledgerFile').click();
  el('ledgerFile').onchange = async e => {
    const file = e.target.files[0];
    if (!file) return;
    e.target.value = '';
    try {
      if (file.size > 16000000) throw Error('File too large.');
      const data = JSON.parse(await file.text());
      if (data?.format !== O.format) throw Error('Expected a PARALLAX-004 ledger.');
      if (ledger.length) throw Error('Use a fresh tab to import. This session already has entries.');
      ledger = O.validate(data.rows);
      refresh();
      status('Loaded '+ledger.length+' entries.');
    } catch (err) { status('Import failed. '+err.message); }
  };
  window.addEventListener('beforeunload',e=>{
    if (dirty) { e.preventDefault(); e.returnValue = true; }
  });
})();
