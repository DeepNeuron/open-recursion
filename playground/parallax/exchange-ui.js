'use strict';

const ExchangeView = (() => {
  const el = byId, val = id=>el(id).value;
  const pct = x=>x===null ? 'Withheld' : (100*x).toFixed(1)+'%';
  const pp = x=>x===null ? '—' : (x>1e-10?'+':'')+
    (Math.abs(x)<1e-10 ? 0 : 100*x).toFixed(1)+' pp';
  const own = ()=>val('exData')==='own';
  const letters = ['A','B'];
  const layouts = {swap:[1,0],a:[0,0],b:[1,1]};
  let rows=[], ledger=[], groups=[], mode='swap', analysis=null;

  function example(kind) {
    const data = [];
    const envs = [
      {access:'raw',pattern:'Two timed hits',origin:'R-17',evidence:'Two hits nine seconds apart, both above threshold.'},
      {access:'brief',pattern:'Pooled hit',origin:'R-17',evidence:'The summary says at least one hit. Times and counts are absent.'}
    ];
    const people = ['Mira','Sol'];
    const profiles = kind==='persist' ? [[0.80,0.65],[0.40,0.30]] : [[0.80,0.40],[0.70,0.30]];
    for (const [i,observer] of people.entries()) {
      const base = {observer,domain:'Radio',alternative:null,result:null};
      for (const [j,env] of envs.entries()) {
        const offsets = kind==='thin' && i===1 && j===0 ? [-3,0,3] : [-8,-6,-3,-1,1,3,6,8];
        offsets.forEach((offset,k)=>{
          const origin = 'trial-'+i+'-'+j+'-'+k;
          data.push({...base,...env,date:'2026-05-0'+(k+1),origin,question:origin+' · Replication within 24 hours?',
            p:profiles[i][j]+offset/100});
        });
      }
      const j = kind==='same' ? 0 : i;
      data.push({...base,...envs[j],date:'2026-06-01',p:profiles[i][j]+(i ? -0.02 : 0.03),
        question:'Will a second station detect the radio pulse within 24 hours?'});
    }
    return data;
  }
  function choose(id,items) {
    el(id).replaceChildren(...items.map(([label,key])=>new Option(label,key)));
    el(id).disabled = items.length<2;
  }
  function trialErrors() {
    if (!analysis) return;
    const errors = letters.map((letter,i)=>{
      const input = el('exObserved'+letter), p = analysis.matrix[i][1-i].p;
      if (!input.value) return null;
      if (!input.validity.valid) return letter+' · enter 0 to 100';
      return letter+' · '+Math.abs(input.valueAsNumber-p*100).toFixed(1)+' pp absolute error';
    });
    el('exErrors').textContent = errors.filter(Boolean).join('   /   ');
  }
  function plot() {
    const {inputs,matrix,before} = analysis;
    const root = el('exPlot');
    root.replaceChildren();
    document.querySelectorAll('[data-ex]').forEach(b=>press(b,mode===b.dataset.ex));
    const selected = layouts[mode];
    const values = selected.map((j,i)=>{
      const original = matrix[i][i].p, estimate = matrix[i][j].p;
      const block = make('div');
      const shift = original===null || estimate===null ? null : estimate-original;
      block.append(make('h3',letters[i]+' · '+inputs[i].observer+'   /   '+pp(shift)));
      for (const [name,p] of [['Original model',original],['With '+letters[j]+'’s evidence',estimate]]) {
        const line = make('div',null,'ex-line');
        const rail = make('div',null,'ex-track'), bar = make('span');
        bar.style.width = (p || 0)*100+'%';
        rail.append(bar);
        line.append(make('span',name),make('strong',pct(p)),rail);
        block.append(line);
      }
      root.append(block);
      return estimate;
    });
    let finding = 'A complete comparison needs more matched records. Inspect missing cells below.';
    if (!values.includes(null) && before!==null) {
      const now = values[0]-values[1];
      const opposite = Math.abs(now)>1e-10 && Math.abs(before)>1e-10 && before*now<0;
      finding = 'Modeled gap (A − B) · '+pp(before)+' → '+pp(now)+'. '+
        (opposite ? 'The predicted ordering reverses.' : Math.abs(now)<1e-10 ? 'The estimates coincide.' :
          'The estimates remain '+(100*Math.abs(now)).toFixed(1)+' percentage points apart.');
    }
    el('exFinding').textContent = finding;
  }
  function show() {
    const result = Exchange.reconstruct(rows,Number(val('exA')),Number(val('exB')));
    analysis = result;
    const {inputs,matrix,decomposition:d} = result;
    el('exTitle').textContent = result.question;
    el('exNote').textContent = (own()?'Local ledger':'Fictional trials')+' · '+result.domain+' · '+result.date+
      ' · Only earlier forecasts enter the model.';
    el('exLinked').textContent = result.linked ?
      'Both packets trace to the same acquisition. A different summary adds no independent measurement.' :
      'Acquisition labels alone cannot establish independence.';
    const packets = el('exPackets'), grid = el('exMatrix'), sources = el('exSources');
    packets.replaceChildren();
    grid.replaceChildren();
    sources.replaceChildren();
    inputs.forEach((r,i)=>{
      const box = make('div');
      box.append(make('h3',letters[i]+' · '+r.observer+' · '+StandingLab.access[r.access]),
        make('strong',pct(r.reported)+' recorded'),make('p',r.evidence),
        make('small',(r.pattern || 'No pattern')+' · '+(r.origin || 'Missing ID')));
      packets.append(box);
      matrix[i].forEach((c,j)=>{
        const card = make('div',null,i===j?'original':'exchanged');
        const name = letters[i]+' reading '+letters[j]+'’s evidence';
        card.append(make('h3',name),make('strong',pct(c.p)),
          make('small','n='+c.n+' · '+(c.range ? 'Omit one · '+c.range.map(pct).join(' – ') : c.reasons.join('. '))));
        grid.append(card);
        const details = make('details'), x=c.excluded;
        details.append(make('summary',name+' · '+c.n+' matches'),
          make('p','Excluded · '+x.unmatched+' unmatched, '+x.noId+' missing ID, '+x.target+' target reuse, '+x.repeated+' repeated.'));
        const list = make('ol');
        for (const trial of c.support) list.append(make('li',[trial.date,trial.question,trial.origin,pct(trial.p)].join(' · ')));
        details.append(list);
        sources.append(details);
      });
    });
    el('exSplit').textContent = d ?
      'Average observer difference · '+pp(d.observer)+'   /   Average evidence difference · '+pp(d.environment)+
      '   /   Interaction · '+pp(d.interaction)+'. These contrasts use all four cells.' :
      'The four-way comparison is withheld because at least one cell lacks support.';
    el('exReplay').textContent = 'Original model minus recorded answer · A '+pp(result.replayErrors[0])+
      '   /   B '+pp(result.replayErrors[1])+'. Large misses are a reason to question the exchange model.';
    letters.forEach((letter,i)=>{
      const input = el('exObserved'+letter);
      input.value = '';
      input.disabled = matrix[i][1-i].p===null;
    });
    mode = 'swap';
    trialErrors();
    plot();
  }
  function chooseB() {
    const ids = groups[Number(val('exQuestion'))].filter(i=>i!==Number(val('exA')));
    choose('exB',ids.map(i=>[rows[i].observer,i]));
    show();
  }
  function chooseA() {
    choose('exA',groups[Number(val('exQuestion'))].map(i=>[rows[i].observer,i]));
    chooseB();
  }
  function populate() {
    rows = own() ? ledger : example(val('exData'));
    groups = Exchange.groups(rows);
    choose('exQuestion',groups.map(([i],k)=>[rows[i].date+' · '+rows[i].domain+' · '+rows[i].question,k]));
    el('exResults').hidden = el('exExport').disabled = !groups.length;
    if (!groups.length) {
      choose('exA',[]);
      choose('exB',[]);
      analysis = null;
      el('exNote').textContent = 'Add or import two forecasts with the same question, domain and date, from different observers. Give earlier comparable trials the same access and pattern labels.';
      return;
    }
    chooseA();
  }
  el('exData').onchange = populate;
  el('exQuestion').onchange = chooseA;
  el('exA').onchange = chooseB;
  el('exB').onchange = show;
  for (const b of document.querySelectorAll('[data-ex]')) b.onclick = ()=>{ mode=b.dataset.ex; plot(); };
  for (const l of letters) el('exObserved'+l).oninput = trialErrors;
  el('exGo').onclick = ()=>{
    el('dataset').value = 'own';
    el('dataset').onchange();
    requestAnimationFrame(()=>el('logbook').scrollIntoView());
  };
  el('swapOwn').onclick = ()=>{el('exData').value='own'; populate();};
  el('exExport').onclick = ()=>{
    if (!analysis) return;
    const data = {format:'PARALLAX-007/v1',synthetic:!own(),view:mode,analysis,
      method:'Row = observer. Column = packet. Mean prior reported probability per observer, domain, access and exact pattern. Minimum five distinct acquisitions.',
      limits:'Forecast reconstruction only. Excludes target outcomes and replay answers. No causal or credibility verdict.'};
    const url = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    const a = make('a');
    a.href = url;
    a.download = 'PARALLAX-007-reconstruction.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),10000);
  };
  populate();
  return {setLedger(data) {
    if (data!==ledger) {
      ledger=data;
      if (own()) populate();
    }
  }};
})();
