'use strict';

// PARALLAX-006. Retrospective, time-separated calibration and transfer controls.
const Longitudinal = ((O,S) => {
  const minimum = 5;
  const mean = (a,f) => a.length ? a.reduce((v,r)=>v+f(r),0)/a.length : null;
  const id = r => (r.origin || '').trim().toLowerCase();
  const cell = r => r.access+'-'+S.band(r.p);
  const loss = (p,y) => (p-y)**2;
  function describe(rows) {
    const n = rows.length, yes = rows.reduce((sum,r)=>sum+r.y,0);
    const forecast = mean(rows,r=>r.p), frequency = mean(rows,r=>r.y);
    return {n,yes,forecast,frequency,interval:S.interval(yes,n),
      gap:n ? Math.abs(forecast-frequency) : null,brier:mean(rows,r=>loss(r.p,r.y))};
  }

  function windowSample(rows,deadline,used,counts) {
    const access = {}, kept = [], excluded = {pending:0,access:0,verification:0,missing:0,reused:0};
    for (const r of rows) {
      const a = r.access || 'unknown';
      access[a] = (access[a] || 0)+1;
      if (!r.result || r.result.date>deadline) excluded.pending++;
      else if (['unknown','closed'].includes(a)) excluded.access++;
      else if (r.result.check!=='independent') excluded.verification++;
      else if (!id(r)) excluded.missing++;
      else if (used.has(id(r)) || counts.get(id(r))>1) excluded.reused++;
      else kept.push({date:r.date,question:r.question,access:a,origin:r.origin,p:r.p,
        y:r.result.y,known:r.result.date,source:r.result.source,check:r.result.check});
    }
    return {total:rows.length,deadline,access,excluded,kept,...describe(kept)};
  }

  function counts(rows) {
    const frequencies = new Map();
    for (const r of rows) frequencies.set(id(r),(frequencies.get(id(r)) || 0)+1);
    return frequencies;
  }

  function evaluate(rows,settings) {
    O.validate(rows);
    const {observer,domain,target,from,split,end} = settings;
    if (![from,split,end].every(O.validDate) || from>=split || split>end ||
        !observer || !domain || target===domain) throw Error('Check dates and select distinct domains.');
    const cutoff = new Date(Date.parse(split)-86400000).toISOString().slice(0,10);
    const scope = rows.filter(r=>r.observer===observer && from<=r.date && r.date<=end &&
      (r.domain===domain || r.domain===target)).sort((a,b)=>a.date.localeCompare(b.date));
    const earlier = scope.filter(r=>r.domain===domain && r.date<split);
    const later = scope.filter(r=>r.date>=split);
    // Later provenance can disqualify a test case, never alter the frozen baseline.
    const base = windowSample(earlier,cutoff,new Set(),counts(earlier));
    const used = new Set(earlier.map(id)), testIds = counts(later);
    const recent = windowSample(later.filter(r=>r.domain===domain),end,used,testIds);
    const other = windowSample(later.filter(r=>r.domain===target),end,used,testIds);
    const months = new Map();
    for (const r of scope.filter(r=>r.domain===domain)) {
      const month = r.date.slice(0,7), access = r.access || 'unknown';
      const period = r.date<split ? 'Earlier' : 'Test';
      const key = month+period;
      if (!months.has(key)) months.set(key,{month,period,total:0,access:{},trials:[]});
      const m = months.get(key);
      m.total++;
      m.access[access] = (m.access[access] || 0)+1;
    }
    for (const w of [base,recent]) {
      const period = w===base ? 'Earlier' : 'Test';
      for (const r of w.kept) months.get(r.date.slice(0,7)+period).trials.push(r);
    }
    const timeline = [...months.values()].map(({trials,...month})=>({...month,...describe(trials)}));
    const keys = [...new Set([base,recent,other].flatMap(w=>w.kept.map(cell)))].sort();
    const cells = keys.map(key=>{
      const [access,band] = key.split('-');
      const [before,after,away] = [base,recent,other].map(w=>describe(w.kept.filter(r=>cell(r)===key)));
      const shared = Math.min(before.n,after.n);
      return {key,access,band:Number(band),before,after,away,weight:shared>=minimum ? shared : 0,
        frozen:before.n>=minimum ? (before.yes+1)/(before.n+2) : null};
    });
    const weight = cells.reduce((n,c)=>n+c.weight,0);
    const matched = label => weight ? cells.reduce((v,c)=>v+c.weight*c[label].gap,0)/weight : null;
    const drift = {weight,early:matched('before'),late:matched('after')};
    drift.change = weight ? drift.late-drift.early : null;
    const frozen = new Map(cells.map(c=>[c.key,c.frozen]));
    function score(sample) {
      const tested = sample.kept.filter(r=>frozen.get(cell(r))!==null);
      const raw = mean(tested,r=>loss(r.p,r.y));
      const adjusted = mean(tested,r=>loss(frozen.get(cell(r)),r.y));
      return {n:tested.length,unmatched:sample.n-tested.length,raw,adjusted,
        penalty:tested.length ? adjusted-raw : null};
    }
    const control = score(recent), transfer = score(other);
    const label = transfer.n<10 ? 'insufficient' : transfer.penalty>1e-10 ? 'worse' :
      transfer.penalty < -1e-10 ? 'better' : 'tie';
    return {settings:{observer,domain,target,from,split,end},base,recent,other,months:timeline,
      cells,drift,control,transfer,label};
  }
  return {evaluate};
})(typeof module !== 'undefined' ? require('./observer.js') : ObserverLab,
   typeof module !== 'undefined' ? require('./standing.js') : StandingLab);
if (typeof module !== 'undefined') module.exports = Longitudinal;
