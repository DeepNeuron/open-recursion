'use strict';

const StandingView = (() => {
  const S = StandingLab, el = byId;
  const labels = ['0–<20%','20–<40%','40–<60%','60–<80%','80–100%'];
  const pct = n => (100*n).toFixed(1)+'%';
  const options = (id,map) => el(id).replaceChildren(
    ...Object.entries(map).map(([k,v])=>new Option(v,k)));
  options('forecastAccess',S.access);
  options('verifyCheck',S.verification);
  options('stLink',S.links);

  // Constructed examples use separate trials, never public atlas cases.
  function example(access,domain='Radio') {
    const rows = [];
    const levels = access==='raw' ? [1,3,5,7,9] : [5,5,5,5,5];
    const base = {observer:'A',domain,access,evidence:S.access[access],alternative:null};
    const count = domain==='Radio' ? 50 : 4;
    for (let i=0;i<count;i++) {
      const bin = i%5;
      const date = new Date(Date.UTC(2026,0,1+i*2)).toISOString().slice(0,10);
      const known = new Date(Date.UTC(2026,0,2+i*2)).toISOString().slice(0,10);
      rows.push({...base,date,question:'Trial '+(i+1)+' · Signal above threshold?',
        origin:access+'-'+i,p:(2*bin+1)/10,
        result:{y:Number(Math.floor(i/5)<levels[bin]),date:known,
          check:'independent',source:'Synthetic answer key '+(i+1)}});
    }
    rows.push({...base,date:'2026-06-01',question:'Will the next observation exceed the instrument threshold?',
      origin:'R-17',p:0.85,result:null});
    return rows;
  }
  const examples = [example('raw'),example('brief'),example('raw','Infrared'),example('closed')];
  let ledger = [], packet = null;
  const own = () => el('stSource').value==='own';
  function bar(title,fraction,kind) {
    const line = make('div',null,kind), track = make('div'), fill = make('span');
    fill.style.width = 100*fraction+'%';
    track.append(fill);
    line.append(make('span',title),make('strong',pct(fraction)),track);
    el('stBars').append(line);
  }
  function plot(s) {
    const entries = el('stPlot');
    entries.replaceChildren();
    s.calibration.forEach((cell,i)=>{
      const row = make('div',null,i===s.selected?'selected':'');
      const rail = make('div',null,'st-rail');
      if (cell.count) {
        const ci = make('div',null,'st-ci');
        ci.style.left = 100*cell.interval[0]+'%';
        ci.style.width = 100*(cell.interval[1]-cell.interval[0])+'%';
        rail.append(ci);
        for (const type of ['mean','observed']) {
          const dot = make('span',null,type);
          dot.style.left = 100*cell[type]+'%';
          rail.append(dot);
        }
      }
      const note = cell.count ? pct(cell.mean)+' → '+pct(cell.observed)+' · '+cell.yes+'/'+cell.count :
        'No matched trials';
      const text = make('span',note);
      if (cell.count) text.append(make('small','95% interval '+cell.interval.map(pct).join(' – ')));
      row.append(make('b',labels[i]),rail,text);
      entries.append(row);
    });
  }
  function draw() {
    const root = el('stBars'), explain = el('stExplain'), tag = el('stTag');
    const prior = el('stPrior').valueAsNumber/100;
    packet = null;
    root.replaceChildren();
    el('stLimit').textContent = '';
    el('stHistory').hidden = true;
    const empty = own() && !ledger.length;
    el('stInputs').hidden = el('stCase').disabled = empty;
    if (empty) {
      el('stQuestion').textContent = 'Add or import a forecast in My ledger.';
      el('stEvidence').textContent = '';
      tag.textContent = 'No records';
      explain.textContent = 'The synthetic examples stay separate from your records.';
      return;
    }
    const choice = Number(el('stCase').value);
    const rows = own() ? ledger : examples[choice];
    const index = own() ? choice : rows.length-1;
    const r = rows[index];
    el('stQuestion').textContent = r.question;
    el('stEvidence').textContent = [r.date,r.observer,r.domain,S.access[r.access || 'unknown'],
      'Acquisition '+(r.origin || 'unknown'),'Forecast '+pct(r.p)].join(' · ');
    if (!el('stPrior').validity.valid || !Number.isFinite(prior)) {
      tag.textContent = 'Check prior';
      explain.textContent = 'Enter a probability between 0.01% and 99.99%.';
      return;
    }
    const ids = el('stIds').value.split(',').map(x=>x.trim()).filter(Boolean);
    const s = S.assess(rows,index,prior,el('stLink').value,ids);
    packet = {format:'PARALLAX-005/v1',synthetic:!own(),analysis:s,
      method:'Five equal-width probability bands. Add one per class per band. Require 10 per outcome and 5 in band.',
      limits:'Assumed independence and stable reporting. Source labels and dates are unauthenticated. No general rating.'};
    el('stHistory').hidden = false;
    const cell = s.calibration[s.selected];
    bar('Your prior',prior,'prior');
    bar('Observer forecast',r.p,'report');
    if (s.blocked.length) {
      tag.textContent = 'Update withheld';
      explain.textContent = s.blocked.map(k=>S.reasons[k]).join(' ');
      el('stLimit').textContent = 'No likelihood ratio applied. Missing information does not count against the claim.';
    } else {
      tag.textContent = 'Illustrative model';
      bar('Your revised estimate',s.updated,'revised');
      explain.textContent = 'This band appeared in '+cell.yes+' of '+s.yes+' yes cases and '+
        (cell.count-cell.yes)+' of '+s.no+' no cases. After smoothing, the odds multiplier is '+s.ratio.toFixed(2)+'×.';
      el('stLimit').textContent = 'Assumes the report adds conditionally independent evidence and the historical pattern still holds.';
    }
    const metrics = el('stMetrics');
    metrics.replaceChildren();
    for (const [name,metric] of [
      ['Earlier in domain',String(s.total)],['Matched trials',String(s.n)],
      ['Brier loss',s.n?s.brier.toFixed(3):'—'],
      ['Band calibration gap',cell.count?(100*Math.abs(cell.mean-cell.observed)).toFixed(1)+' pp':'—']
    ]) {
      const block = make('div');
      block.append(make('h3',name),make('strong',metric));
      metrics.append(block);
    }
    plot(s);
    const x = s.excluded;
    el('stExcluded').textContent = 'Excluded in order · '+x.unresolved+' not yet resolved · '+x.access+
      ' unmatched access · '+x.verification+' without independent verification · '+x.origin+
      ' missing acquisition ID · '+x.reused+' reused acquisition · '+x.ambiguous+' in repeated groups.';
    el('stRecords').replaceChildren(...s.support.map(v=>make('li',
      [v.date,v.question,v.origin,pct(v.p),v.y?'Yes':'No',v.known,v.source].join(' · '))));
  }

  function resetCase() {
    el('stIds').value = '';
    el('stPrior').value = own() ? '50' : '20';
    el('stLink').value = own() ? 'unknown' : 'independent';
    draw();
  }
  function populate() {
    if (own()) {
      el('stCase').replaceChildren(...ledger.map((r,i)=>
        new Option([r.date,r.observer,r.domain,r.question].join(' · '),i)).reverse());
    } else {
      options('stCase',['Radio · Original readings','Radio · Summary only','Infrared · Sparse history','Radio · No access']);
    }
    resetCase();
  }
  el('stSource').onchange = populate;
  el('stCase').onchange = () => own() ? resetCase() : draw();
  el('stLink').onchange = draw;
  el('stPrior').oninput = el('stIds').oninput = draw;
  el('stGo').onclick = () => {
    el('dataset').value = 'own';
    el('dataset').onchange();
    requestAnimationFrame(()=>el('logbook').scrollIntoView());
  };
  el('assessOwn').onclick = () => {el('stSource').value='own'; populate();};
  el('stExport').onclick = () => {
    if (!packet) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(packet,null,2)],{type:'application/json'}));
    const a = make('a');
    a.href = url;
    a.download = 'PARALLAX-005-assessment.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),10000);
  };
  populate();
  return {setLedger(rows) {
    if (ledger!==rows) {
      ledger = rows;
      if (own()) populate();
    }
  }};
})();
