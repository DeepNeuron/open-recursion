'use strict';

// PARALLAX-009. Generate conditional predictions, never mutate the source atlas.
const Resolution = (() => {
  const C = typeof module === 'undefined' ? Convergence : require('./convergence.js');
  const names = ['Reobserve U','Reobserve V','Reobserve W','Audit W convention','Shared clock'];
  const defaults = () => ({costs:[4,4,3,1,6],budget:8,anchor:4});
  const valid = t=>Number.isInteger(t) && Math.abs(t)<=10000;

  function plan({observers,bridges}, policy=defaults()) {
    const {costs,budget,anchor}=policy;
    if (!Array.isArray(costs) || costs.length!==5 ||
        ![...costs,budget].every(n=>valid(n) && n>=0) || !valid(anchor))
      throw Error('Use integer costs and budget from 0 to 10000 and a signed clock offset within ±10000.');
    const before=C.glue(observers,bridges);
    const candidates=[];
    const result={before,candidates,minimum:null,optima:[]};
    if (before.charts.some(c=>!c.origins)) return {...result,status:'local failure'};
    if (bridges.includes(null)) return {...result,status:'missing bridge'};
    if (before.status==='glues') return {...result,status:'already aligned',minimum:0};

    const [a,b]=before.charts.map(c=>c.origins);
    function add(d,actions) {
      const predicted=a.map((x,i)=>d-x+b[i]);
      if (!predicted.every(valid)) return;
      const witness=C.glue(observers,predicted);
      if (witness.status!=='glues') throw Error('Invalid resolution witness');
      const cost=actions.reduce((sum,i)=>sum+costs[i],0);
      candidates.push({actions,d,cost,predicted,witness,affordable:cost<=budget});
    }
    // Local plans preserve at least one bridge. Its demand fixes the target,
    // so every other incompatible bridge has exactly one required replacement.
    for (const d of new Set(before.offsets.map(o=>o.d))) {
      const edits=before.offsets.filter(o=>o.d!==d).map(o=>o.i);
      add(d,edits);
      if (edits.includes(2) && before.offsets[2].d===d+1)
        add(d,edits.map(i=>i===2?3:i));
    }
    // A separately calibrated common reference may supersede all three.
    add(anchor,[4]);
    candidates.sort((x,y)=>x.cost-y.cost || x.d-y.d);
    if (!candidates.length) return {...result,status:'out of range'};
    result.minimum=candidates[0].cost;
    result.optima=candidates.filter(p=>p.cost===result.minimum);
    return {...result,status:result.minimum<=budget?'conditional':'over budget'};
  }

  function replay(config,policy,index,values) {
    const p=plan(config,policy).candidates[index];
    if (!p || !p.affordable) throw Error('Choose a feasible plan.');
    if (values===null) return {status:'inconclusive',after:null};
    const after=C.glue(config.observers,values);
    if (!values.every(valid) || !values.every((v,i)=>v===config.bridges[i] ||
        p.actions.includes(i) || p.actions.includes(4) || (i===2 && p.actions.includes(3))))
      throw Error('Only the measured bridges can change.');
    if (p.actions.includes(3) && ![config.bridges[2],config.bridges[2]-1].includes(values[2]))
      throw Error('The W convention either applies or leaves W unchanged.');
    const matches=p.predicted.every((v,i)=>values[i]===v);
    return {status:matches?'prediction matched':'prediction missed',after};
  }
  return {names,defaults,plan,replay};
})();
if (typeof module!=='undefined') module.exports=Resolution;
