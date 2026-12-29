'use strict';

const TimelineView = (() => {
  const el = byId, val = id=>el(id).value;
  const access = StandingLab.access;
  const bands = ['0–<20%','20–<40%','40–<60%','60–<80%','80–100%'];
  const own = ()=>val('tlData')==='own';
  let ledger = [], rows = [], report = null;

  function demo(mode) {
    const data = [];
    for (let month=1;month<=6;month++) {
      const later = month>3;
      const group = (domain,channel,n,rate) => {
        for (let i=0;i<n;i++) {
          const date = '2026-0'+month+'-'+String(i+1).padStart(2,'0');
          const origin = [domain,channel,month,i].join('-');
          data.push({observer:'Station A',domain,access:channel,date,origin,question:origin+' above threshold?',
            evidence:access[channel],p:0.85,alternative:null,result:{date,y:Number(i<Math.round(rate*n)),
              check:'independent',source:'Synthetic key '+origin}});
        }
      };
      const mix = mode==='mix';
      group('Radio','raw',mix && !later ? 20 : mode==='drift' && month<3 ? 20 : 10, later && mode==='drift' ? 0.3 : 0.6);
      group('Radio','brief',mix && later || mode==='drift' && month>4 ? 20 : 10,0.2);
      if (later) group('Infrared','raw',10,mode==='drift' ? 1 : 0.6);
    }
    return data;
  }
  const pct = x => x===null ? '—' : (x*100).toFixed(1)+'%';
  const signed = (x,scale,unit) => {
    if (x===null) return '—';
    const y = Math.abs(x)<1e-10 ? 0 : x*scale;
    return (y>0?'+':'')+y.toFixed(scale===100?1:3)+unit;
  };
  const points = x=>signed(x,100,' pp');
  const score = x=>x===null ? '—' : x.toFixed(3);
  const change = (a,b) => a===null || b===null ? null : b-a;
  function select(id,items) {
    const values = [...new Set(items)];
    el(id).replaceChildren(...values.map(x=>new Option(x,x)));
    el(id).disabled = values.length<2;
  }
  function line(parent,...parts) {
    const row = make('div');
    for (const part of parts) row.append(make('span',part));
    el(parent).append(row);
  }
  function plotAccess(s) {
    const modes = Object.keys(access).filter(k=>s.months.some(m=>m.access[k]));
    el('tlLegend').replaceChildren(...modes.map(k=>make('span',access[k],'tl-'+k)),make('span','Pooled calibration gap','tl-month'));
    const months = el('tlMonths');
    months.replaceChildren();
    for (const m of s.months) {
      const row = make('div'), bar = make('div',null,'tl-bar');
      const description = [];
      for (const k of modes) {
        const count = m.access[k] || 0;
        if (!count) continue;
        const segment = make('span',null,'tl-'+k);
        segment.style.width = count/m.total*100+'%';
        segment.title = access[k]+' · '+count+'/'+m.total;
        if (count/m.total>=0.14) segment.textContent = Math.round(100*count/m.total)+'%';
        description.push(segment.title);
        bar.append(segment);
      }
      bar.setAttribute('role','img');
      bar.setAttribute('aria-label',description.join(', '));
      const gap = make('div',null,'tl-month-gap');
      const marker = make('span');
      marker.style.width = pct(m.gap ?? 0);
      gap.append(marker);
      row.append(make('span',m.month+' · '+m.period),bar,make('span','n='+m.total),
        gap,make('span',pct(m.gap)+' gap · '+m.n+'/'+m.total));
      months.append(row);
    }
    const mix = w=>modes.map(k=>access[k]+' '+(w.access[k]||0)+'/'+w.total).join(' · ');
    el('tlShift').textContent = s.base.total && s.recent.total ?
      'Earlier · '+mix(s.base)+'   /   Later · '+mix(s.recent) :
      'Select dates with source-domain forecasts on both sides of the split.';
  }
  function draw() {
    report = null;
    el('tlResults').hidden = el('tlExport').disabled = true;
    const status = el('tlStatus');
    if (!rows.length) {
      status.textContent = 'Add or import forecasts in My ledger. Access, acquisition and verification details are needed for scoring.';
      return;
    }
    if (!val('tlSplit') || val('tlSplit')<=val('tlStart') || val('tlSplit')>val('tlEnd')) {
      status.textContent = 'Select at least two forecast days. The first test day must follow the start and fall on or before the end date.';
      return;
    }
    const settings = {observer:val('tlWho'),domain:val('tlDomain'),target:val('tlTarget'),
      from:val('tlStart'),split:val('tlSplit'),end:val('tlEnd')};
    let s;
    try { s = Longitudinal.evaluate(rows,settings); }
    catch (err) { status.textContent = err.message; return; }
    const {base,recent,other,drift,control,transfer} = s;
    report = {format:'PARALLAX-006/v1',synthetic:!own(),analysis:s,
      method:'Five bands by access. At least 5 source observations. Frozen probability (yes+1)/(n+2). Penalty = adjusted Brier minus raw. Direction requires 10 target cases.',
      limits:'Exploratory replay. Dates, acquisition IDs and independence are declared. No causal interpretation.'};
    el('tlResults').hidden = el('tlExport').disabled = false;
    status.textContent = (own() ? 'Local records' : 'Synthetic records')+' · Earlier outcomes frozen through '+base.deadline+
      '. Later results include only outcomes known by '+recent.deadline+'.';
    el('tlTag').textContent = settings.domain;
    const cards = el('tlCards');
    cards.replaceChildren();
    for (const [label,value,note] of [
      ['Pooled gap change',points(change(base.gap,recent.gap)),pct(base.gap)+' → '+pct(recent.gap)],
      ['Matched gap change',points(drift.change),pct(drift.early)+' → '+pct(drift.late)],
      ['Transfer penalty',signed(transfer.penalty,1,''),settings.target ? 'Brier difference · n='+transfer.n : 'No second domain']
    ]) {
      const card = make('div');
      card.append(make('h3',label),make('strong',value),make('small',note));
      cards.append(card);
    }
    plotAccess(s);
    el('tlCells').replaceChildren();
    el('tlIntervals').replaceChildren();
    line('tlCells','Access · band','Earlier gap','Later gap','Frozen estimate');
    for (const c of s.cells) {
      const name = access[c.access]+' · '+bands[c.band];
      const gap = w=>pct(w.gap)+' (n='+w.n+')';
      line('tlCells',name+(c.weight?' · matched':''),gap(c.before),gap(c.after),pct(c.frozen));
      const describe = w=>w.n ? pct(w.forecast)+' predicted, '+pct(w.frequency)+' observed ['+
        w.interval.map(pct).join(' – ')+']' : 'no trials';
      el('tlIntervals').append(make('p',name+'. Earlier · '+describe(c.before)+'. Later · '+describe(c.after)+'.'));
    }
    el('tlDrift').textContent = !drift.weight ?
      'No comparison. Need five eligible cases in the same access category and forecast band in each period.' :
      'Matched gap '+pct(drift.early)+' → '+pct(drift.late)+'. '+(Math.abs(drift.change)<1e-10 ?
        'No net change under common weights. A pooled shift can reflect the mix of cases.' :
        'The gap '+(drift.change>0?'grew':'shrank')+' after matching on recorded access and forecast band.')+
      ' Eligible forecasts · '+base.n+'/'+base.total+' earlier, '+recent.n+'/'+recent.total+' later.';
    el('tlTransfer').replaceChildren();
    line('tlTransfer','Later trials','Original loss','Adjusted loss','Penalty');
    for (const [label,test,w] of [[settings.domain+' · control',control,recent],[settings.target,transfer,other]]) {
      if (label) line('tlTransfer',label+' · '+test.n+'/'+w.total,score(test.raw),score(test.adjusted),signed(test.penalty,1,''));
    }
    const verdict = {insufficient:'Too few matched target trials to describe transfer direction.',
      worse:'The frozen adjustment increased loss in the target domain.',
      better:'The frozen adjustment reduced loss in the target domain.',
      tie:'The target losses were equal.'};
    const comparison = control.n<10 ? 'Too few later source trials for a control.' :
      control.penalty>1e-10 ? 'The adjustment increased loss in the source domain. Check for a broader change over time.' :
      'The same adjustment did not increase loss in the later source control.';
    el('tlVerdict').textContent = settings.target ? verdict[s.label]+' '+comparison :
      'Choose an observer with forecasts in two domains to test transfer.';
    el('tlAudit').replaceChildren();
    for (const [label,w,test] of [['Earlier source',base],['Later source',recent],['Target',other]]) {
      const x = w.excluded;
      el('tlAudit').append(make('p',label+' · '+w.n+'/'+w.total+' eligible. Excluded · '+x.pending+
        ' pending, '+x.access+' missing or closed access, '+x.verification+' without independent verification, '+
        x.missing+' missing ID, '+x.reused+' reused IDs.'+(test?' No supported source band for '+test.unmatched+' eligible trials.':'')));
    }
  }
  function targets() {
    select('tlTarget',rows.filter(r=>r.observer===val('tlWho') && r.domain!==val('tlDomain')).map(r=>r.domain));
    draw();
  }
  function domains() {
    select('tlDomain',rows.filter(r=>r.observer===val('tlWho')).map(r=>r.domain));
    targets();
  }
  function populate() {
    rows = own() ? ledger : demo(val('tlData'));
    select('tlWho',rows.map(r=>r.observer));
    const dates = rows.map(r=>r.date).sort();
    el('tlStart').value = own() ? dates[0] || '' : '2026-01-01';
    const uniqueDays = [...new Set(dates)];
    el('tlSplit').value = own() ? uniqueDays[Math.floor(uniqueDays.length/2)] || '' : '2026-04-01';
    el('tlEnd').value = own() ? rows.map(r=>r.result?.date || r.date).sort().at(-1) || '' : '2026-06-30';
    domains();
  }
  el('tlData').onchange = populate;
  el('tlWho').onchange = domains;
  el('tlDomain').onchange = targets;
  for (const k of ['tlTarget','tlStart','tlSplit','tlEnd']) el(k).onchange = draw;
  el('tlGo').onclick = () => {
    el('dataset').value = 'own';
    el('dataset').onchange();
    requestAnimationFrame(()=>el('logbook').scrollIntoView());
  };
  el('compareOwn').onclick = () => {el('tlData').value='own'; populate();};
  el('tlExport').onclick = () => {
    if (!report) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
    const a = make('a');
    a.href = url;
    a.download = 'PARALLAX-006-analysis.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),10000);
  };
  populate();
  return {setLedger(data) {
    if (ledger!==data) {
      ledger = data;
      if (own()) populate();
    }
  }};
})();
