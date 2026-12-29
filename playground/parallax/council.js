'use strict';

// PARALLAX-010. Finite, synthetic, one-step decisions with persistent dissent.
const Council=(()=>{
  const models=['Coherent lab','Partial dephasing','Outcome mixture'];
  const agents=['Mira · human','Sol · AI','Ira · human'];
  const roles=['Acquire','Analyze','Audit'];
  const tests=['Record 0','Interference +'];
  // Each row is a different measurement on fresh balanced preparations.
  const ideal=[[.5,.5,.5],[1,.75,.5]];
  const flip=.02;
  const likelihood=ideal.map(row=>row.map(p=>flip+(1-2*flip)*p));
  const actions=[
    {name:'Interference campaign',value:[100,45,10],roles:[.25,.55,.20]},
    {name:'Split fresh batches',value:[76,80,74],roles:[.35,.30,.35]},
    {name:'Record campaign',value:[22,59,100],roles:[.60,.15,.25]}
  ];
  const friend={models,tests,ideal,likelihood,actions};
  function clock(snapshot) {
    const {before}=snapshot.report;
    check(before.status==='obstructed' && before.offsets.length===3 && !snapshot.outcome?.after?.origins);
    const shifts=[...new Set(before.offsets.map(o=>o.d))].sort((a,b)=>a-b);
    const lo=shifts[0], hi=shifts.at(-1);
    // One split model. Distinct middle demands, if present, are not silently
    // treated as a fixed solution. They enter the variable-shift hypothesis.
    const ideal=[[1,1,1],[0,1/shifts.length,1]];
    return {
      models:['Fixed '+lo+' ms','Variable shift','Fixed '+hi+' ms'],
      tests:['A repeats U → V','Shift equals '+hi+' ms'],shifts,ideal,
      likelihood:ideal.map(row=>row.map(p=>flip+(1-2*flip)*p)),
      actions:actions.map((a,i)=>({...a,name:['Check low shift','Split calibration','Check high shift'][i]}))
    };
  }
  // Columns are agents. Each role starts with eight matched trial outcomes.
  const wins=[[7,4,5],[4,7,5],[5,4,7]];
  const defaults=()=>({delay:1,protection:0});
  const ids=[0,1,2];
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
  const best=(items,key)=>items.reduce((a,b)=>b[key]>a[key]+1e-10?b:a);
  const check=(ok)=>{if(!ok) throw Error('Invalid council policy or event.');};

  // Corrections cite the original event. Every model is replayed from the same ledger.
  function replay(events,likelihood) {
    check(Array.isArray(events));
    const excluded=new Set();
    events.forEach((e,i)=>{
      check(e && typeof e==='object');
      if (e.type==='withdraw') {
        check(Number.isInteger(e.at) && e.at>=0 && e.at<i &&
          events[e.at].type!=='withdraw' && !excluded.has(e.at));
        excluded.add(e.at);
      } else if (e.type==='probe') {
        check(ids.includes(e.role) && Array.isArray(e.pass) && e.pass.length===3 &&
          [0,1,2].every(j=>typeof e.pass[j]==='boolean'));
      } else check(e.type==='trial' && [0,1].includes(e.test) && typeof e.yes==='boolean');
    });
    check(events.length-2*excluded.size<=160);
    const counts=wins.map(row=>row.map(k=>({k,n:8})));
    const logWeights=[0,0,0];
    events.forEach((e,i)=>{
      if (excluded.has(i) || e.type==='withdraw') return;
      if (e.type==='probe') counts[e.role].forEach((c,j)=>{c.n++;c.k+=Number(e.pass[j]);});
      else likelihood[e.test].forEach((p,m)=>{logWeights[m]+=Math.log(e.yes?p:1-p);});
    });
    const relative=logWeights.map(x=>Math.exp(x-Math.max(...logWeights)));
    const total=relative.reduce((x,y)=>x+y);
    const skills=counts.map(row=>row.map(({k,n})=>{
      const mean=(k+1)/(n+2);
      return {k,n,mean,sd:Math.sqrt(mean*(1-mean)/(n+3))};
    }));
    const uncertainty=skills.map((row,role)=>({role,variance:row.reduce((s,x)=>s+x.sd**2,0)}));
    return {withdrawn:[...excluded],weights:relative.map(x=>x/total),logWeights,
      skills,nextProbe:best(uncertainty,'variance').role};
  }

  function solve(events=[],policy=defaults(),snapshot=null) {
    const scenario=snapshot?clock(snapshot):friend;
    const {likelihood,models,actions}=scenario;
    const {delay,protection}=policy;
    check(Number.isFinite(delay) && delay>=0 && delay<=100 &&
      Number.isFinite(protection) && protection>=0 && protection<=1);
    const state=replay(events,likelihood);
    const {weights,skills}=state;
    const assignments=[];
    for (const a of ids) for (const b of ids) if (a!==b) assignments.push([a,b,3-a-b]);
    const teams=actions.map(action=>{
      const options=assignments.map(team=>{
        const quality=dot(action.roles,team.map((agent,r)=>skills[r][agent].mean));
        return {team,quality,utility:action.value.map(x=>x*quality)};
      });
      // All gross payoffs are positive. Higher quality dominates for this action in every model.
      return {name:action.name,options,...best(options,'quality')};
    });
    function evaluate(strategy,utility) {
      const mean=dot(weights,utility), floor=Math.min(...utility);
      return {...strategy,utility,mean,floor,score:(1-protection)*mean+protection*floor};
    }
    const now=teams.map((t,i)=>evaluate({action:i},t.utility));
    const choose=best(now,'score');
    const forecasts=likelihood.map((row,test)=>{
      const plans=[];
      for (const yes of ids) for (const no of ids) {
        const utility=row.map((p,m)=>p*now[yes].utility[m]+(1-p)*now[no].utility[m]-delay);
        plans.push(evaluate({test,yes,no},utility));
      }
      const plan=best(plans,'score');
      return {...plan,chance:dot(weights,row),gain:plan.score-choose.score};
    });
    // Precommitment to a contingent policy, with one extra test at most.
    const decision=best([choose,...forecasts],'score');
    const dissent=models.map((name,m)=>{
      const preferred=best(now.map(a=>({action:a.action,value:a.utility[m]})),'value');
      return {name,preferred:preferred.action,regret:Math.max(0,preferred.value-decision.utility[m])};
    });
    return {...state,scenario,teams,now,choose,forecasts,decision,dissent};
  }
  return {models,agents,roles,tests,ideal,flip,likelihood,actions,wins,defaults,solve};
})();
if (typeof module!=='undefined') module.exports=Council;
