'use strict';

// PARALLAX-005. A local sensitivity analysis, never a participant rating.
const StandingLab = (O => {
  const access = {unknown:'Unknown', raw:'Original readings', brief:'Summary only',
    direct:'Readings + source log', closed:'No access'};
  const verification = {unknown:'Unknown', independent:'Independent check', shared:'Shared source', self:'Self-report'};
  const links = {unknown:'Unknown dependence', copy:'Already in my prior',
    separate:'Separate, dependence unclear', independent:'Conditionally independent'};
  const reasons = {
    access:'Access is missing or closed. Establish what the observer could inspect.',
    origin:'The report has no acquisition ID. Trace its upstream evidence.',
    copy:'This source is already counted. Repeating its report adds no new evidence.',
    unknown:'Check whether the report reuses evidence behind your prior.',
    separate:'Separate acquisitions can share errors. Conditional independence remains open.',
    sparse:'Insufficient matched history. Seek more independently resolved trials in this access group.'
  };
  const band = p => Math.min(4,Math.floor(p*5));
  const key = s => s.trim().toLowerCase();

  // Wilson interval for an observed event frequency, assuming independent trials.
  function interval(yes,n) {
    if (!n) return null;
    const z = 1.96, q = yes/n, den = 1+z*z/n;
    const center = (q+z*z/(2*n))/den;
    const half = z*Math.sqrt(q*(1-q)/n+z*z/(4*n*n))/den;
    return [Math.max(0,center-half),Math.min(1,center+half)];
  }

  function assess(rows,index,prior,link,priorIds=[]) {
    O.validate(rows);
    const target = rows[index];
    if (!Number.isInteger(index) || !target || !Number.isFinite(prior) || prior <= 0 || prior >= 1 ||
        !Object.hasOwn(links,link) || !Array.isArray(priorIds) ||
        !priorIds.every(x=>typeof x==='string')) throw Error('Invalid comparison');
    const {observer,domain,date,p,question,evidence,access:mode='unknown',origin=''} = target;
    const conditions = {observer,domain,date,p,question,evidence,access:mode,origin,prior,link,priorIds};
    const history = rows.filter(r=>r.observer===observer && r.domain===domain && r.date<date);
    const seen = new Map();
    const excluded = {unresolved:0,access:0,verification:0,origin:0,reused:0,ambiguous:0};
    const priorSet = new Set(priorIds.map(key).filter(Boolean));
    for (const r of history) {
      if (!r.result || r.result.date >= date) excluded.unresolved++;
      else if (r.access !== mode || ['unknown','closed'].includes(mode)) excluded.access++;
      else if (r.result.check !== 'independent') excluded.verification++;
      else if (!r.origin) excluded.origin++;
      else if (key(r.origin)===key(origin) || priorSet.has(key(r.origin))) excluded.reused++;
      else {
        const id = key(r.origin);
        if (!seen.has(id)) seen.set(id,[]);
        seen.get(id).push(r);
      }
    }
    // Exclude whole repeated groups. Picking a favorable representative would leak discretion.
    const support = [];
    for (const group of seen.values()) {
      if (group.length !== 1) excluded.ambiguous += group.length;
      else {
        const r = group[0];
        support.push({question:r.question,date:r.date,origin:r.origin,p:r.p,
          y:r.result.y,known:r.result.date,source:r.result.source,check:r.result.check});
      }
    }
    const n = support.length, yes = support.reduce((v,r)=>v+r.y,0), no = n-yes;
    const calibration = Array.from({length:5},(_,i)=>{
      const sample = support.filter(r=>band(r.p)===i);
      const count = sample.length, hits = sample.reduce((v,r)=>v+r.y,0);
      return {count,yes:hits,mean:count ? sample.reduce((v,r)=>v+r.p,0)/count : null,
        observed:count ? hits/count : null,interval:interval(hits,count)};
    });
    const brier = n ? support.reduce((v,r)=>v+(r.p-r.y)**2,0)/n : null;
    const selected = band(p), cell = calibration[selected];
    const blocked = [];
    if (['unknown','closed'].includes(mode)) blocked.push('access');
    if (!origin) blocked.push('origin');
    if (priorSet.has(key(origin)) || link==='copy') blocked.push('copy');
    else if (link!=='independent') blocked.push(link);
    if (yes<10 || no<10 || cell.count<5) blocked.push('sparse');
    let ratio=null, updated=null;
    if (!blocked.length) {
      // Symmetric add-one smoothing over five report bands within each outcome.
      ratio = ((cell.yes+1)/(yes+5)) / ((cell.count-cell.yes+1)/(no+5));
      updated = prior*ratio/(1-prior+prior*ratio);
    }
    return {conditions,total:history.length,excluded,support,n,yes,no,brier,calibration,selected,
      blocked,ratio,updated};
  }
  return {access,verification,links,reasons,assess,band,interval};
})(typeof module !== 'undefined' ? require('./observer.js') : ObserverLab);
if (typeof module !== 'undefined') module.exports = StandingLab;
