'use strict';

// PARALLAX-004. Keep modeled evidence separation and forecast performance independent.
const ObserverLab = (F => {
  const axes = {a:F.access, b:F.access, lineage:F.lineage, sourceLog:F.sourceLog};
  const stages = ['capture', 'access', 'release'];
  function compare(settings, side, change, value) {
    if (!['A','B'].includes(side) || !Object.hasOwn(axes,change) ||
        !Object.hasOwn(axes[change],value)) throw Error('Invalid comparison');
    function project(config) {
      // Do not condition on either observer's report or a downstream check.
      const rows = F.enumerate({...config,reportA:'any',reportB:'any'});
      return F.models.map(model => {
        const paths = rows.filter(r => r.id === model.id);
        return stages.map(stage => new Set(paths.map(row => {
          if (stage === 'capture') return F.readings[row['raw'+side]];
          if (stage === 'release') return F.reports[row['report'+side]];
          return row['view'+side] + ' · ' + F.log[row['audit'+side]];
        })));
      });
    }
    const before = project(settings), after = project({...settings,[change]:value});
    const pairs = [];
    for (let i=0; i<F.models.length; i++) for (let j=i+1; j<F.models.length; j++) {
      const distinct = sets => stages.map((_,k) =>
        ![...sets[i][k]].some(x => sets[j][k].has(x)));
      pairs.push({i,j,before:distinct(before),after:distinct(after)});
    }
    return {before,after,pairs};
  }

  const format = 'PARALLAX-004/v1';
  function validDate(s) {
    return typeof s === 'string' && /^\d{4}-\d\d-\d\d$/.test(s) &&
      Number.isFinite(Date.parse(s)) && new Date(s).toISOString().slice(0,10) === s;
  }
  const text = s => typeof s === 'string' && !!s.trim() && s === s.trim() && s.length <= 400;
  const prob = p => Number.isFinite(p) && p >= 0 && p <= 1;
  function validate(rows) {
    if (!Array.isArray(rows) || rows.length > 2000) throw Error('Expected at most 2,000 entries.');
    const seen = new Set();
    for (const r of rows) {
      if (!r || ![r.observer,r.domain,r.question,r.evidence].every(text) ||
          !validDate(r.date) || !prob(r.p)) throw Error('Invalid forecast or missing context.');
      // Older ledgers lack access, origin and resolution independence. Keep these unknown.
      if ((r.pattern !== undefined && r.pattern !== '' && !text(r.pattern)) ||
          (r.access !== undefined && !['unknown','closed','raw','direct','brief'].includes(r.access)) ||
          (r.origin !== undefined && r.origin !== '' && (!text(r.origin) || r.origin.includes(','))) ||
          (r.result?.check !== undefined && !['unknown','independent','self','shared'].includes(r.result.check)))
        throw Error('Invalid source or verification details.');
      if (r.alternative !== null && (!prob(r.alternative?.p) || !text(r.alternative.change) ||
          [r.alternative.benefit,r.alternative.risk].some(v=>v != null && !text(v))))
        throw Error('Provide both the alternative and its changed assumption.');
      if (r.result !== null && (!validDate(r.result?.date) || r.result.date < r.date ||
          ![0,1].includes(r.result.y) || !text(r.result.source)))
        throw Error('Resolution needs a source, a binary outcome and a date on or after the forecast.');
      const key = JSON.stringify([r.observer,r.domain,r.question]).toLowerCase();
      if (seen.has(key)) throw Error('Duplicate observer, domain and question. Include the event window in the question.');
      seen.add(key);
    }
    return rows;
  }

  function resolve(rows,index,result) {
    if (!rows[index] || rows[index].result !== null) throw Error('Select an unresolved forecast.');
    return validate(rows.map((r,i) => i === index ? {...r,result} : r));
  }

  function stats(rows,observer,domain,asOf) {
    if (!validDate(asOf)) throw Error('Select a valid cutoff date.');
    const history = rows.filter(r => r.observer === observer && r.domain === domain && r.date <= asOf)
      .map(r => r.result && r.result.date <= asOf ? r : {...r,result:null})
      .sort((a,b) => a.date.localeCompare(b.date));
    const scored = history.filter(r => r.result).sort((a,b) => a.result.date.localeCompare(b.result.date));
    let correct=0, calls=0, loss=0, bias=0, paired=0, gain=0, wins=0, losses=0;
    const series = [];
    for (const [index,{p,alternative,result:{date,y}}] of scored.entries()) {
      if (p !== 0.5) {
        calls++;
        if (Number(p > 0.5) === y) correct++;
      }
      loss += (p-y)**2;
      bias += p-y;
      if (alternative) {
        const delta = (p-y)**2 - (alternative.p-y)**2;
        paired++;
        gain += delta;
        if (delta > 0) wins++;
        if (delta < 0) losses++;
      }
      if (series.at(-1)?.date !== date) series.push({date});
      const point = series.at(-1);
      point.n = index+1;
      point.brier = loss/point.n;
      point.accuracy = calls ? correct/calls : null;
    }
    const n = scored.length;
    return {history,series,n,calls,correct,accuracy:calls ? correct/calls : null,
      brier:n ? loss/n : null,bias:n ? bias/n : null,
      paired,gain:paired ? gain/paired : null,wins,losses};
  }
  return {validDate,compare,stages,axes,validate,resolve,stats,format};
})(typeof module !== 'undefined' ? require('./field.js') : Field);
if (typeof module !== 'undefined') module.exports = ObserverLab;
