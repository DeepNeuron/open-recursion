'use strict';

// PARALLAX-007 estimates reported probabilities, not event frequencies.
const Exchange = (O => {
  const minimum = 5;
  const norm = value => (value || '').trim().toLowerCase();
  const sameQuestion = (a,b) => a.domain===b.domain && a.date===b.date &&
    a.question===b.question && norm(a.observer)!==norm(b.observer);
  const packet = r => ({observer:r.observer,access:r.access || 'unknown',pattern:r.pattern || '',
    origin:r.origin || '',evidence:r.evidence,reported:r.p});
  const missing = p => p===null;
  const delta = (x,y) => missing(x) || missing(y) ? null : x-y;

  function groups(rows) {
    const byQuestion = new Map();
    rows.forEach((r,i)=>{
      const key = JSON.stringify([r.domain,r.date,r.question]);
      if (!byQuestion.has(key)) byQuestion.set(key,[]);
      byQuestion.get(key).push(i);
    });
    return [...byQuestion.values()].filter(g=>g.length>=2)
      .sort((a,b)=>rows[b[0]].date.localeCompare(rows[a[0]].date));
  }

  function reconstruct(rows,left,right) {
    O.validate(rows);
    const a = rows[left], b = rows[right];
    if (![left,right].every(Number.isInteger) || !a || !b || !sameQuestion(a,b))
      throw Error('Select two different observers on the same dated question and domain.');
    const {date,domain,question} = a;
    const inputs = [packet(a),packet(b)];
    const targetIds = new Set(inputs.map(r=>norm(r.origin)));
    const linked = inputs.every(r=>r.origin) && targetIds.size===1;
    function response(observer) {
      const past = rows.filter(r=>r.observer===observer && r.domain===domain && r.date<date &&
        norm(r.question)!==norm(question));
      const counts = new Map();
      for (const r of past) {
        const id = norm(r.origin);
        counts.set(id,(counts.get(id)||0)+1);
      }
      return inputs.map(env=>{
        const reasons = [];
        if (inputs.some(r=>!r.origin)) reasons.push('Missing target acquisition ID');
        if (['unknown','closed'].includes(env.access)) reasons.push('Access unknown or closed');
        if (!env.pattern) reasons.push('Missing evidence pattern');
        const excluded = {unmatched:0,noId:0,target:0,repeated:0};
        const support = [];
        for (const r of past) {
          const id = norm(r.origin);
          if (!env.pattern || env.access!==r.access || env.pattern!==r.pattern) excluded.unmatched++;
          else if (!id) excluded.noId++;
          else if (targetIds.has(id)) excluded.target++;
          else if (counts.get(id)>1) excluded.repeated++;
          else support.push({date:r.date,question:r.question,origin:r.origin,p:r.p});
        }
        const n = support.length;
        if (n<minimum) reasons.push('Need at least five distinct earlier acquisitions');
        const sum = support.reduce((s,r)=>s+r.p,0);
        const p = reasons.length ? null : sum/n;
        const loo = missing(p) ? null : support.map(r=>(sum-r.p)/(n-1));
        return {p,n,range:loo ? [Math.min(...loo),Math.max(...loo)] : null,
          reasons,excluded,support};
      });
    }
    // Row fixes the observer, column fixes the information environment.
    const matrix = inputs.map(r=>response(r.observer));
    const [[aa,ab],[ba,bb]] = matrix.map(line=>line.map(c=>c.p));
    const before = delta(aa,bb), after = delta(ab,ba);
    const complete = !missing(before) && !missing(after);
    const decomposition = complete ? {
      observer:(before+after)/2,environment:(before-after)/2,
      interaction:(aa-ab)-(ba-bb)
    } : null;
    return {date,domain,question,inputs,linked,matrix,
      recordedGap:a.p-b.p,before,after,changes:[delta(ab,aa),delta(ba,bb)],
      replayErrors:[delta(aa,a.p),delta(bb,b.p)],decomposition};
  }
  return {groups,reconstruct,minimum};
})(typeof module !== 'undefined' ? require('./observer.js') : ObserverLab);
if (typeof module !== 'undefined') module.exports = Exchange;
