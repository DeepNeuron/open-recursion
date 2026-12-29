'use strict';

function exportParallax(filename,packet) {
  const url=URL.createObjectURL(new Blob([JSON.stringify(packet,null,2)],{type:'application/json'}));
  const link=make('a');
  link.href=url;
  link.download=filename;
  link.click();
  setTimeout(()=>URL.revokeObjectURL(url),10000);
}

const ResolutionView=(()=>{
  const R=Resolution, el=byId;
  let config,policy,report,index,outcome;
  const defaults=R.defaults();
  const inputs=[...R.names,'Budget','Reference shift (ms)'].map((name,i)=>{
    const label=make('label',name), input=make('input');
    input.type='number';
    input.min=i===6?-10000:0;
    input.max=10000;
    input.required=true;
    input.defaultValue=[...defaults.costs,defaults.budget,defaults.anchor][i];
    input.oninput=()=>render();
    label.append(input);
    el('rsPrices').append(label);
    return input;
  });
  const explain={
    'missing bridge':'Share the missing records in Convergence before planning.',
    'local failure':'Inspect each local loop first. A cross-station change cannot repair a local failure.',
    'already aligned':'All three links admit common origins. No intervention needed.',
    'out of range':'No predicted reading fits the instrument range.',
    'over budget':'No plan fits this budget. The original conflict remains open.'
  };
  const triple=xs=>xs.map(x=>x===null?'?':x).join(' · ');
  function render(selected=0) {
    outcome=null;
    report=null;
    el('rsPlans').replaceChildren();
    el('rsTry').hidden=true;
    el('rsCouncil').hidden=true;
    el('rsExport').disabled=!el('rsPrices').checkValidity();
    if (el('rsExport').disabled) {
      el('rsMinimum').textContent='Check the highlighted inputs';
      el('rsResult').textContent='Use whole numbers within the stated range.';
      return;
    }
    const values=inputs.map(i=>i.valueAsNumber);
    policy={costs:values.slice(0,5),budget:values[5],anchor:values[6]};
    report=R.plan(config,policy);
    const {before,status,minimum,candidates,optima}=report;
    el('rsBaseline').textContent='U · V · W   /   '+triple(config.bridges)+' ms';
    el('rsDemand').textContent=before.offsets.length===3 ?
      'Implied shifts   '+triple(before.offsets.map(o=>o.d))+' ms' : status;
    el('rsMinimum').textContent=minimum===null?'No ranking':minimum===0 && !candidates.length?
      'Already aligned':('Minimum cost · '+minimum+(optima.length>1?'   /   '+optima.length+' tied':''));
    index=candidates.length?selected:null;
    candidates.forEach((p,i)=>{
      const b=button('',()=>render(i),'px-row');
      b.append(make('span',p.actions.map(x=>R.names[x]).join(' + ')),make('strong',String(p.cost)),
        make('small','Predict '+triple(p.predicted)+' ms  →  shift '+p.d+' ms'+(p.affordable?'':' · over budget')));
      b.disabled=!p.affordable;
      press(b,i===index && p.affordable);
      el('rsPlans').append(b);
    });
    el('rsResult').textContent=explain[status] || 'Select an outcome to rerun the gluing test. The source atlas stays unchanged.';
    el('rsCouncil').hidden=before.status!=='obstructed' || before.offsets.length!==3;
    if (status!=='conditional') return;
    const p=candidates[index];
    el('rsTry').hidden=false;
    el('rsPrediction').textContent='U · V · W must read '+triple(p.predicted)+' ms. '+
      (p.actions.includes(3)?'Require a documented +1 ms bias at W.':'Verify against fresh calibration data.');
  }
  function simulate(values) {
    outcome=R.replay(config,policy,index,values);
    const a=outcome.after;
    el('rsCouncil').hidden=!!a?.origins;
    el('rsResult').textContent='Simulation · '+outcome.status+'. '+(a?.origins?
      'Common origins in ms → A ('+a.origins[0].join(', ')+'), B ('+a.origins[1].join(', ')+').':
      'Keep the original obstruction open.');
  }
  function load(atlas) {
    config=JSON.parse(JSON.stringify(atlas));
    el('rsPrices').reset();
    render();
  }
  const snapshot=()=>report && ({format:'PARALLAX-009/v1',synthetic:true,config,policy,
    actions:R.names,report,index,outcome});
  el('rsReset').onclick=()=>load(Convergence.defaultPair());
  el('rsSplit').onclick=()=>load({...Convergence.defaultPair(),bridges:[4,0,3]});
  el('rsYes').onclick=()=>simulate(report.candidates[index].predicted);
  el('rsNo').onclick=()=>simulate(config.bridges);
  el('rsUnknown').onclick=()=>simulate(null);
  el('rsExport').onclick=()=>exportParallax('PARALLAX-009-resolution.json',snapshot());
  load(Convergence.defaultPair());
  return {load,snapshot};
})();
