'use strict';

const el=id=>document.getElementById(id);
const labels={
  challenge:['Open a challenge','Task and common pass criterion'],
  evidence:['Submit evidence','Finding or answer'],
  revision:['Revise my evidence','Replacement and reason'],
  dissent:['Record dissent','Contested assumption or conclusion'],
  response:['Respond','Reply or clarification'],
  decision:['Record a decision','Chosen action and rationale'],
  resolve:['Resolve with evidence','How does this record answer the objection?'],
  accept_risk:['Accept risk','Why proceed despite the unresolved facts?'],
  reopen:['Reopen','What changed or remains unanswered?'],
  probe:['Assess a matched trial','Rubric, evidence and assessment rationale']
};
let key='', state, tag='', pinned, mode='all', busy=false, retry;
const action=()=>el('action').value;
const target=()=>Number(el('target').value);
const dimensions=['roots','via','models','retrievers','edges'];
const transitions=['resolve','accept_risk','reopen'];
const assessed=()=>['probe','decision',...transitions].includes(action());
const text=(tag,value)=>{
  const element=document.createElement(tag);
  element.textContent=value;
  return element;
};
function card(e) {
  const box=document.createElement('article');
  box.append(text('small','#'+e.id+' · '+e.type.toUpperCase()+' · '+e.author+
    ' / '+state.members[e.author]+(e.target?' → #'+e.target:'')+(e.role?' / '+e.role:'')),
    text('p',e.text));
  if (e.source) box.append(text('div','Source · '+e.source));
  if (e.lineage) for (const [name,values] of Object.entries(e.lineage))
    box.append(text('div',name+' · '+values.join(', ')));
  if (e.revisit) box.append(text('div','Revisit if · '+e.revisit));
  if (e.type==='dissent') {
    box.append(text('div',e.evidence?'Evidence · #'+e.evidence:'No evidence cited'));
    if (e.correction) box.append(text('div','Proposed correction · '+e.correction));
  }
  if (e.basis) box.append(text('div','Reviewed evidence · #'+e.basis));
  if (e.scope) box.append(text('div','Risk scope · '+e.scope));
  if (e.outcomes) box.append(text('div',e.outcomes.map(o=>'#'+o.ref+(o.pass?' pass':' fail')).join(' · ')));
  box.append(text('div',e.created+' UTC · saw v'+e.seen));
  return box;
}
function showHistory() {
  const events=[...state.events].reverse();
  const entries=events.filter(e=>mode==='all' || (mode==='evidence'?state.evidence.includes(e.id):e.type===mode));
  el('stream').replaceChildren(...(entries.length?entries.map(card):[text('p','No matching entries yet.')]));
  showCases();
}
function canReview(c) {
  return state.kind==='human' && c.objector!==state.me && c.producer!==state.me;
}

function challenge(e) {
  while (e.type!=='challenge') e=state.events[e.target-1];
  return e.id;
}

function showCases() {
  const cases=[...state.objections].reverse();
  const counts={open:0,risk_accepted:0,resolved:0};
  const expanded=new Set([...document.querySelectorAll('#minority details[open]')].map(d=>d.dataset.case));
  const cards=[];
  for (const c of cases) {
    counts[c.status]++;
    if ((c.status==='resolved')!==archive) continue;
    const original=state.events[c.id-1], current=state.events[c.since-1];
    const item=card(original);
    item.className='case '+c.status;
    const titles={open:c.since===c.id?'Open':'Reopened',resolved:'Evidence reviewed',risk_accepted:'Risk accepted · facts disputed'};
    item.prepend(text('b',titles[c.status]+' / '+c.severity));
    if (c.status==='resolved') item.append(text('div','Reviewed by '+current.author+' against #'+c.basis+' · '+current.text));
    if (c.status==='risk_accepted') item.append(text('div','Owner · '+current.author+' / '+current.scope+' · '+current.text));
    if (current.type==='revision') item.append(text('div','Review again · #'+current.id+' superseded #'+current.target));
    if (current.type==='reopen') item.append(text('div','Reopened by '+current.author+' · '+current.text));
    const history=document.createElement('details');
    history.dataset.case=c.id;
    history.open=expanded.has(String(c.id));
    history.append(text('summary','Inspect target and history'));
    const ids=new Set([c.target,...c.timeline]);
    if (c.evidence) ids.add(c.evidence);
    for (const id of c.timeline) {
      const e=state.events[id-1];
      if (e.basis) ids.add(e.basis);
    }
    for (const id of [...ids].sort((a,b)=>a-b)) history.append(card(state.events[id-1]));
    item.append(history);
    const actions=text('div','');
    actions.className='bar';
    const options=c.status==='open'?(canReview(c)?['resolve','accept_risk']:[]):['reopen'];
    for (const type of [...options,'response']) {
      const b=text('button',labels[type][0]);
      b.onclick=()=>{
        if (el('message').value && !confirm('Start a new entry and clear the current draft?')) return;
        el('compose').reset();
        el('action').value=type;
        fields();
        el('target').value=String(c.id);
        assessments();
        el('message').focus();
      };
      actions.append(b);
    }
    item.append(actions);
    cards.push(item);
  }
  el('active').textContent='Review · '+counts.open+' open / '+counts.risk_accepted+' risk';
  el('archive').textContent='Resolved · '+counts.resolved;
  el('active').setAttribute('aria-pressed',String(!archive));
  el('archive').setAttribute('aria-pressed',String(archive));
  el('minority').replaceChildren(...(cards.length?cards:[text('p',archive?'No evidence-based closures yet.':'No outstanding objections.')]));
}

let archive=false;
el('active').onclick=()=>{archive=false;showCases();};
el('archive').onclick=()=>{archive=true;showCases();};

function citations() {
  const type=action(), resolving=type==='resolve';
  const parent=state.events[target()-1];
  const select=el('citation');
  el('pickCitation').hidden=!resolving && type!=='dissent';
  select.required=resolving;
  select.replaceChildren(new Option(resolving?'Select current evidence':'No evidence cited',''));
  if (!parent || el('pickCitation').hidden) return;
  const task=challenge(parent);
  const c=state.objections.find(x=>x.id===parent.id);
  for (const e of state.events) {
    if (!['evidence','revision'].includes(e.type) || challenge(e)!==task) continue;
    if (resolving && (!state.evidence.includes(e.id) || e.author===state.me || e.id<c.since)) continue;
    select.append(new Option('#'+e.id+' · '+e.author+' · '+e.text.slice(0,60),e.id));
  }
  if (resolving && select.options.length===1)
    select.options[0].text='Need fresh evidence from another member';
}

function assessments() {
  citations();
  const panel=el('outcomes');
  panel.replaceChildren();
  if (action()!=='probe') return;
  panel.append(text('p','Choose at least two different authors. Check the exact version you reviewed.'));
  for (const e of state.events) {
    if (e.author===state.me || !['evidence','revision'].includes(e.type)) continue;
    let root=e;
    while (root.type==='revision') root=state.events[root.target-1];
    if (root.target!==target()) continue;
    const label=text('label','#'+e.id+' · '+e.author+' · '+e.text.slice(0,60));
    const select=document.createElement('select');
    select.dataset.ref=e.id;
    select.append(new Option('Unassessed',''),new Option('Pass','pass'),new Option('Fail','fail'));
    label.append(select);
    panel.append(label);
  }
}
function fields() {
  const type=action(), old=target();
  el('prompt').textContent=labels[type][1];
  el('pickRole').hidden=type!=='challenge';
  el('pickTarget').hidden=type==='challenge';
  el('pickSource').hidden=!['revision','evidence'].includes(type);
  el('lineage').hidden=el('pickSource').hidden;
  el('pickRevisit').hidden=type!=='dissent';
  el('details').hidden=type!=='dissent';
  el('pickScope').hidden=type!=='accept_risk';
  el('scope').required=type==='accept_risk';
  const options=state.events.filter(e=>{
    if (transitions.includes(type)) {
      if (e.type!=='dissent') return false;
      const c=state.objections.find(x=>x.id===e.id);
      return type==='reopen'?c.status!=='open':c.status==='open' && canReview(c);
    }
    if (type==='revision') return e.author===state.me && state.evidence.includes(e.id);
    if (['probe','decision','evidence'].includes(type)) return e.type==='challenge';
    return type!=='challenge';
  });
  el('target').replaceChildren(...options.reverse().map(e=>new Option('#'+e.id+' · '+e.author+' · '+e.text.slice(0,50),e.id)));
  if (options.some(e=>e.id===old)) el('target').value=String(old);
  else if (transitions.includes(type)) {
    el('target').prepend(new Option('Select an objection',''));
    el('target').value='';
  }
  el('target').required=type!=='challenge';
  pinned=state.version;
  el('refresh').hidden=true;
  el('notice').textContent=type!=='challenge' && !options.length?'No eligible entry yet.':'';
  assessments();
}
function showOverlap() {
  const display=x=>x===null?'unknown':x.toFixed(2);
  const panel=el('overlap');
  const open=new Set([...panel.querySelectorAll('details[open]')].map(d=>d.id));
  panel.replaceChildren();
  if (!state.independence.length) panel.append(text('p','Add evidence to trace its sources.'));
  for (const a of [...state.independence].reverse()) {
    const card=text('article','');
    card.append(text('small','#'+a.challenge+' · '+a.role+' · '+a.observers+' members'),
      text('p',a.complete?'Effective observers · '+display(a.effective_observers):
        'Estimate withheld · missing or outdated source history'));
    for (const [root,count] of Object.entries(a.root_counts))
      card.append(text('div',root+' × '+count+(a.complete && count===1?' · exclusive':'')));
    const detail=text('details','');
    detail.id='trace-'+a.challenge;
    detail.open=open.has(detail.id);
    detail.append(text('summary','Inspect reports and shared dependencies'));
    for (const r of a.reports) {
      const refs=r.via.map(id=>'#'+id).join(', ');
      detail.append(text('div','#'+r.id+' '+r.member+(refs?' via '+refs:'')+' · '+r.status+
        ' · '+(r.roots.join(', ') || 'unknown')+
        (r.stale.length?' · superseded '+r.stale.join(', '):'')+
        (r.missing.length?' · missing '+r.missing.join(', '):'')));
    }
    for (const p of a.pairs) {
      const e=p.matched_errors;
      detail.append(text('small',p.members.join(' + ')));
      for (const [key,ids] of Object.entries(p.shared))
        if (ids.length) detail.append(text('div','Shared '+key+' · '+ids.join(', ')));
      detail.append(text('div','Root cosine '+display(p.root_cosine)+' · Method overlap '+
        display(p.method_jaccard)+' · Error correlation '+display(e.phi)+' ('+e.n+' matched)'));
    }
    card.append(detail);
    panel.append(card);
  }
}

function render(first) {
  el('identity').textContent=state.me+' / '+state.kind;
  el('version').textContent='v'+state.version;
  el('members').textContent=Object.entries(state.members).map(([a,k])=>a+' ('+k+')').join(' · ');
  const pct=x=>(x*100).toFixed(1)+'%';
  el('profiles').replaceChildren(...state.profiles.map(p=>text('article',
    p.role+' · '+p.member+' · '+p.passed+'/'+p.n+' · '+pct(p.mean)+' ± '+pct(p.sd)+
    '\nAssessments '+p.probes.map(i=>'#'+i).join(', '))));
  showHistory();
  showOverlap();
  if (first) {
    el('action').replaceChildren(...Object.keys(labels).filter(t=>state.kind==='human' ||
      !['decision','probe','resolve','accept_risk'].includes(t)).map(t=>new Option(labels[t][0],t)));
    fields();
  } else if (pinned!==state.version) {
    el('refresh').hidden=false;
    el('notice').textContent='New event. Review the record before refreshing choices. Your draft still references v'+pinned+'.';
    if (!el('message').value && !el('source').value && !el('revisit').value &&
        !dimensions.some(id=>el(id).value) && !assessed()) fields();
  }
  el('room').hidden=false;
}
async function sync() {
  const headers={Authorization:'Bearer '+key};
  if (tag) headers['If-None-Match']=tag;
  const response=await fetch('/v1/state',{headers});
  if (response.status!==304) {
    if (!response.ok) throw Error('Cannot access this room. Check your key or reconnect.');
    const first=!state;
    state=await response.json();
    tag=response.headers.get('ETag');
    render(first);
  }
  el('join').hidden=true;
  el('status').textContent='Connected · '+state.me+' · updated '+new Date().toLocaleTimeString();
}
async function poll() {
  if (!key || busy) return;
  busy=true;
  try {await sync();}
  catch (err) {
    el('status').textContent='Offline · '+err.message;
    if (!state) key='';
  } finally {busy=false;}
}
el('join').onsubmit=e=>{
  e.preventDefault();
  if (busy) return;
  key=el('token').value.trim();
  el('token').value='';
  poll();
};
el('leave').onclick=()=>location.reload();
el('download').onclick=()=>{
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([JSON.stringify(state,null,2)],{type:'application/json'}));
  link.download='PARALLAX-013-v'+state.version+'.json';
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),10000);
};
el('action').onchange=fields;
el('refresh').onclick=fields;
el('target').onchange=assessments;
for (const b of el('filter').children) b.onclick=()=>{
  mode=b.dataset.mode;
  for (const other of el('filter').children) other.setAttribute('aria-pressed',String(other===b));
  showHistory();
};
el('compose').onsubmit=async e=>{
  e.preventDefault();
  if (busy) {
    el('notice').textContent='Sync in progress. Please resubmit in a moment.';
    return;
  }
  const type=action();
  const event={type,seen:pinned,text:el('message').value.trim()};
  if (type==='challenge') event.role=el('role').value;
  else event.target=target();
  if (['revision','evidence'].includes(type)) {
    event.source=el('source').value.trim();
    const lineage={};
    for (const id of dimensions) {
      const values=el(id).value.split(',').map(v=>v.trim()).filter(Boolean);
      if (values.length) lineage[id]=id==='via'?values.map(Number):values;
    }
    if (Object.keys(lineage).length) event.lineage=lineage;
  }
  if (type==='dissent') {
    event.revisit=el('revisit').value.trim();
    event.severity=el('severity').value;
    if (el('citation').value) event.evidence=Number(el('citation').value);
    if (el('correction').value.trim()) event.correction=el('correction').value.trim();
  }
  if (type==='resolve') event.basis=Number(el('citation').value);
  if (type==='accept_risk') event.scope=el('scope').value.trim();
  if (type==='probe') event.outcomes=[...el('outcomes').querySelectorAll('select')].filter(s=>s.value)
    .map(s=>({ref:Number(s.dataset.ref),pass:s.value==='pass'}));
  if (!retry || JSON.stringify(event)!==JSON.stringify(retry.event)) retry={request:crypto.randomUUID(),event};
  busy=true;
  el('submit').disabled=true;
  try {
    const res=await fetch('/v1/events',{method:'POST',body:JSON.stringify(retry),
      headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'}});
    const result=await res.json();
    if (!res.ok) throw Error(result.error);
    retry=null;
    archive=type==='resolve';
    el('severity').value='unspecified';
    for (const id of ['message','source','revisit','scope','correction',...dimensions]) el(id).value='';
    try {
      await sync();
      fields();
      el('notice').textContent='Recorded #'+result.id;
    } catch {
      el('notice').textContent='Recorded #'+result.id+'. Waiting to reconnect.';
    }
  } catch (err) {el('notice').textContent=err.message;}
  finally {busy=false;el('submit').disabled=false;}
};
setInterval(poll,2000);
