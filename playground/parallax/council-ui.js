'use strict';

(()=>{
  const C=Council, el=byId;
  const pct=x=>x>0 && x<.0005?'<0.05%':(x*100).toFixed(1)+'%';
  const points=x=>x.toFixed(2);
  const row=(target,title,value,detail)=>{
    const box=make('div',null,'px-row');
    box.append(make('span',title),make('strong',value),make('small',detail));
    el(target).append(box);
    return box;
  };
  const fresh=()=>({policy:C.defaults(),events:[],notes:[],snapshot:null});
  const friend=fresh();
  let clock=null, current=friend, result;
  C.agents.forEach(a=>el('coVoice').append(make('option',a)));
  C.roles.forEach(r=>el('coRole').append(make('option',r)));
  const checks=C.agents.map(a=>{
    const label=make('label',a), input=make('input');
    input.type='checkbox';
    label.prepend(input);
    el('coPass').append(label);
    return input;
  });

  function log(event) {
    current.events.push(event);
    render();
  }
  function showEvidence(s,full) {
    el('coContext').textContent=current===friend?
      'Wigner’s friend · A friend records a balanced binary outcome inside a lab. On separate, freshly prepared labs, Wigner can read the record or test interference. The models differ in how much coherence survives. These are physical scenarios, not a verdict on interpretations.':
      'Clock dispute · Original shifts '+current.snapshot.report.before.offsets.map(o=>o.d).join(', ')+
      ' ms. Compare fixed low and high shifts with a shift drawn uniformly from distinct demands on each fresh trial. The unresolved records stay in the export. Only new trials change the weights.';
    s.models.forEach((name,m)=>{
      const b=row('coModels',name,pct(result.weights[m]),s.tests.map((t,i)=>t+'  '+pct(s.likelihood[i][m])).join('  /  '));
      const meter=make('div',null,'co-meter'), bar=make('i');
      bar.style.width=100*result.weights[m]+'%';
      meter.append(bar);
      b.append(meter);
    });
    el('coShared').textContent='Shared prediction · '+s.tests[0]+' has a '+pct(s.likelihood[0][0])+
      ' chance in every model. Only the second test distinguishes them.';
    s.tests.forEach((t,test)=>{
      const buttons=make('div',null,'samples');
      for (const yes of [true,false]) {
        const b=button(t+(yes?' · yes':' · no'),()=>log({type:'trial',test,yes}));
        b.disabled=full;
        buttons.append(b);
      }
      el('coTests').append(buttons);
    });
  }

  function showDecision(s) {
    const {decision:d,choose,forecasts,teams}=result;
    const title=i=>teams[i].name;
    const allocation=i=>teams[i].team.map((a,r)=>C.roles[r]+' → '+C.agents[a].split(' ')[0]).join(' · ');
    const wait=d.test!==undefined;
    el('coAction').textContent=wait?'Test once · '+s.tests[d.test]:'Act now · '+title(d.action);
    el('coPlan').textContent=wait?'If yes, '+title(d.yes)+'. If no, '+title(d.no)+'.':'Use the current evidence. Another test does not improve the score.';
    row('coScores','Act now',points(choose.score),title(choose.action)+' · '+allocation(choose.action));
    forecasts.forEach(f=>row('coScores',s.tests[f.test],points(f.score),
      'Yes '+pct(f.chance)+' · net change '+points(f.gain)+' · break-even cost '+points(f.gain+current.policy.delay)));
    el('coCost').textContent=points(current.policy.delay)+' units';
    el('coFloor').textContent=pct(current.policy.protection);
    el('coTerms').append(make('p','Assumed gross utility by model in display order, then role shares for acquisition, analysis and audit. Multiply gross utility by the corresponding weighted mean of the assigned success estimates. Each person or AI gets one role.','fine'));
    s.actions.forEach((a,i)=>row('coTerms',a.name,pct(teams[i].quality),
      a.value.join(' / ')+' units × team quality · shares '+a.roles.map(pct).join(' / ')+' · '+allocation(i)));
    el('coTerms').append(make('p','Each skill starts with a uniform Beta prior plus eight synthetic trials. Model protection blends the weighted mean with the lowest expected payoff across all three models. One extra trial costs the same under each model.','fine'));
    result.dissent.forEach((x,m)=>row('coRegret',x.name,points(x.regret)+' lost',
      'Prefers '+title(x.preferred)+' · plan payoff '+points(d.utility[m])));
    const selected=wait?[['Yes',d.yes],['No',d.no]]:[['Now',d.action]];
    selected.forEach(([label,i])=>row('coTeams',label+' · '+title(i),pct(teams[i].quality),allocation(i)));
  }
  function showLog(s,full) {
    el('coNotes').replaceChildren();
    current.notes.forEach((n,i)=>row('coNotes',C.agents[n.agent],'After event '+n.after,
      n.issue+' · Revisit if '+n.update));
    const events=current.events;
    el('coProbe').disabled=full;
    if (full) el('coLog').append(make('p','160 active events. Withdraw a record or start a new run.'));
    if (!events.length) el('coLog').append(make('p','No new events yet.','fine'));
    events.forEach((e,i)=>{
      const removed=result.withdrawn.includes(i);
      const detail=e.type==='trial'?s.tests[e.test]+(e.yes?' · yes':' · no'):
        e.type==='probe'?C.roles[e.role]+' · '+e.pass.map(v=>v?'pass':'fail').join(' / '):'Withdraw #'+(e.at+1);
      const b=row('coLog','#'+(i+1),removed?'Withdrawn':'',detail);
      if (!removed && e.type!=='withdraw') {
        const undo=button('Withdraw',()=>log({type:'withdraw',at:i}));
        undo.setAttribute('aria-label','Withdraw event '+(i+1));
        b.querySelector('strong').append(undo);
      }
    });
    el('coLog').scrollTop=el('coLog').scrollHeight;
  }
  function render() {
    const {events,policy,snapshot}=current;
    result=C.solve(events,policy,snapshot);
    const full=events.length-2*result.withdrawn.length>=160;
    for (const id of ['coModels','coScores','coTeams','coRegret','coTests','coLog','coTerms'])
      el(id).replaceChildren();
    press(el('coFriend'),current===friend);
    press(el('coClock'),current===clock);
    showEvidence(result.scenario,full);
    showDecision(result.scenario);
    result.skills.forEach((skills,r)=>{
      const box=row('coTeams',C.roles[r],'','');
      const detail=box.querySelector('small');
      skills.forEach((x,j)=>detail.append(make('div',C.agents[j].split(' ')[0]+' · '+x.k+'/'+x.n+
        ' · '+pct(x.mean)+' ± '+pct(x.sd))));
    });
    el('coExplore').textContent='Try '+C.roles[result.nextProbe]+' next. This role has the largest total uncertainty. Give all three the same fresh task and check each who passed. Unchecked means failure.';
    showLog(result.scenario,full);
  }

  function select(session) {
    current=session;
    el('coDelay').value=session.policy.delay;
    el('coProtect').value=session.policy.protection*100;
    el('coDissent').reset();
    checks.forEach(c=>c.checked=false);
    render();
    el('coRole').selectedIndex=result.nextProbe;
  }
  el('coDissent').onsubmit=e=>{
    e.preventDefault();
    current.notes.push({agent:el('coVoice').selectedIndex,after:current.events.length,
      issue:el('coIssue').value.trim(),update:el('coUpdate').value.trim(),
      policy:{...current.policy},decision:result.decision});
    el('coDissent').reset();
    render();
  };
  el('coProbe').onclick=()=>{
    log({type:'probe',role:el('coRole').selectedIndex,pass:checks.map(c=>c.checked)});
    checks.forEach(c=>c.checked=false);
  };
  el('coProtect').oninput=el('coDelay').oninput=()=>{
    current.policy={delay:el('coDelay').valueAsNumber,protection:el('coProtect').valueAsNumber/100};
    render();
  };
  el('coFriend').onclick=()=>select(friend);
  el('coReset').onclick=()=>{
    if ((current.events.length || current.notes.length) && !confirm('Clear this run and its events? Export first to keep a copy.')) return;
    Object.assign(current,{events:[],notes:[],policy:C.defaults()});
    select(current);
  };
  el('coClock').onclick=()=>{
    if (!clock) {
      const config=Convergence.defaultPair(),policy=Resolution.defaults();
      clock={...fresh(),snapshot:{config,policy,report:Resolution.plan(config,policy),outcome:null}};
    }
    select(clock);
  };
  el('rsCouncil').onclick=()=>{
    if ((clock?.events.length || clock?.notes.length) && !confirm('Replace the previous clock run? Export first to keep a copy.')) return;
    clock={...fresh(),snapshot:ResolutionView.snapshot()};
    select(clock);
    location.hash='council';
  };
  el('coExport').onclick=()=>exportParallax('PARALLAX-010-council.json',{
    format:'PARALLAX-010/v1',synthetic:true,agents:C.agents,roles:C.roles,wins:C.wins,
    trialsPerRole:8,flip:C.flip,...current,result
  });
  select(friend);
})();
