'use strict';

(() => {
  const C=Convergence, el=byId;
  const names=['Mira','Sol'], letters=['U','V','W'];
  const patches=[
    ['Timing','R-17 · Two separated peaks on the receiver clock.'],
    ['Spectrum','S-08 · A nearby channel contains interference.'],
    ['Reference','C-22 · A reference pulse was recorded at both stations.']
  ];
  const statuses={glues:'Origins align',disconnected:'No shared origin',
    obstructed:'Nonzero H¹ class','not-a-cocycle':'Face fails closure'};
  const pct=x=>(100*x).toFixed(1)+'%';
  const gap=x=>x===null?'Unknown':(100*x).toFixed(1)+' pp';
  const clock=x=>(x>0?'+':'')+x+' ms';
  const group=x=>x===0?'0':x===1?'ℤ':'ℤ^'+x;
  const label=i=>letters[i]+' · '+patches[i][0];
  const toggle=(b,x)=>press(b,!!x);
  let config,analysis,selected=3,context=2,scenario;
  const stages=()=>['Private evidence',...Array.from(config.order,x=>'Share '+label(Number(x))),
    'Common prior','Common scale','Common interpretation'];
  for (const order of C.permutations)
    el('cvOrder').add(new Option(Array.from(order,x=>patches[x][0]).join(' → '),order));

  function metric(id,title,value) {
    const box=make('div');
    box.append(make('h3',title),make('strong',value));
    el(id).append(box);
  }
  function renderMap(s) {
    const a=s.atlas, root=el('cvMap');
    root.replaceChildren();
    const header=make('div',null,'cv-grid');
    header.append(make('strong',names[0]+' · '+pct(s.p[0])),make('small','A → B'),make('strong',names[1]+' · '+pct(s.p[1])));
    root.append(header);
    patches.forEach(([name],i)=>{
      const line=make('div',null,'cv-grid');
      for (const side of [0,1]) {
        if (side===1) {
          const link=make('span',a.bridges[i]===null?'Unshared':clock(a.bridges[i]),'cv-link');
          if (a.bridges[i]!==null) link.classList.add('active');
          line.append(link);
        }
        const b=button(letters[i]+' · '+name,()=>{context=i;renderMap(s);
          el('cvMap').querySelectorAll('button')[2*i+side].focus({preventScroll:true});});
        b.setAttribute('aria-label',names[side]+' '+name);
        toggle(b,i===context);
        b.append(make('small',s.visible[side].includes(i)?'Record visible':'Record hidden'));
        line.append(b);
      }
      root.append(line);
    });
    const bottom=make('div',null,'cv-grid');
    for (const [i,c] of a.charts.entries()) {
      if (i===1) bottom.append(make('small','Joint H¹ '+group(a.rank)));
      bottom.append(make('small','H¹ '+group(c.rank)+' · '+statuses[c.status]));
    }
    root.append(bottom);
    el('cvVerdict').textContent=statuses[a.status];
    const description = a.status==='not-a-cocycle' ? 'A declared triple overlap fails. No global cohomology class can be assigned.' :
      a.charts.some(c=>c.period) ? 'An individual observer already has a nonzero loop period. Inspect the local transitions.' :
      a.components>1 ? 'The two local origins are unrelated. No cross-observer comparison is available.' :
      a.offsets.length===1 ? 'One bridge fixes a relative origin. There is no independent loop to test it.' :
      'Required B offsets · '+a.offsets.map(o=>letters[o.i]+' '+clock(o.d)).join(', ')+'. '+
      (a.minBridgeEdit ? 'No single offset works. Minimum total bridge correction with local transitions fixed · '+a.minBridgeEdit+' ms.' :
        'One relative origin fits all visible bridges.');
    el('cvWitness').textContent=description;
    const patch=el('cvPatch');
    patch.replaceChildren(make('h3',label(context)+' neighborhood'),make('p','Physical · '+patches[context][1]));
    const origins=a.charts.map(c=>c.origins ? clock(c.origins[context]) : 'unavailable');
    patch.append(make('p','Mathematical · Local origin relative to U, '+names[0]+' '+origins[0]+', '+names[1]+' '+origins[1]+'.'));
    const weights=config.observers.map(o=>o.interpret[context]);
    const affects=names.map((n,i)=>n+' '+(s.visible[i].includes(context)?
      (s.k===6?(weights[0]+weights[1])/2:weights[i]).toFixed(2):'unseen'));
    patch.append(make('p','Epistemic · Log likelihood ratio, '+affects.join(', ')+'.'));
    const labels=['U → V','V → W','U → W'];
    patch.append(make('p','Local transitions · '+labels.map((name,j)=>name+' ('+
      a.charts.map(c=>clock(c.edges[j])).join(' / ')+')').join(' · ')+'.'));
    const certificate=el('cvCertificate');
    certificate.replaceChildren();
    for (const [i,c] of a.charts.entries())
      certificate.append(make('p',names[i]+' · U → V → W → U · '+clock(c.period)+' · '+(c.face?'triple overlap declared':'no triple overlap')+'.'));
    for (const r of a.cycles)
      certificate.append(make('p','Cross loop · bridge '+letters[r.to]+' forward, '+letters[r.from]+' back · '+clock(r.residual)+'.'));
    if (a.origins) certificate.append(make('p','Joint witness (U,V,W) in ms · A ('+a.origins[0].join(', ')+'), B ('+a.origins[1].join(', ')+').'));
  }

  function choose(index) {
    selected=index;
    const s=analysis.stages[index];
    [...el('cvStages').children].forEach((b,i)=>toggle(b,i===index));
    const notes=['Mira has U and W. Sol has V. Each record counts once.',
      'The first record is now visible to both observers.',
      'Two shared records permit a cross-observer loop test.',
      'Both see every record. Different priors, scales and interpretations can still produce a gap.',
      'Both priors are now 50%. The evidence is unchanged.',
      'Both response scales are now 1. Interpretation can still differ.',
      'Both use the mean interpretation for each record. Agreement is forced by the model.'];
    el('cvStageNote').textContent=notes[index];
    renderMap(s);
  }

  function readings() {
    return C.measured([...el('cvReplay').children].map(row=>[...row.querySelectorAll('input')].map(input=>
      input.value==='' || !input.validity.valid ? null : input.valueAsNumber/100)));
  }
  function readReplay() {
    const entries=readings();
    entries.forEach(({gap:x},k)=>el('cvReplay').children[k].lastChild.textContent=gap(x));
    el('cvMeasured').textContent='Recorded gap · private '+gap(entries[0].gap)+' · shared '+gap(entries[3].gap)+
      ' · final '+gap(entries[6].gap)+'.';
    el('cvExport').disabled=!!el('cvReplay').querySelector(':invalid');
  }
  function number(parent,title,id,value,min,max,step) {
    const wrapper=make('label',title), input=make('input');
    Object.assign(input,{type:'number',id,min,max,step,value,required:true});
    wrapper.append(input);
    parent.append(wrapper);
  }
  function render() {
    analysis=C.reconstruct(config);
    el('cvOrder').value=config.order;
    el('cvError').textContent='';
    document.querySelectorAll('[data-cv]').forEach(b=>toggle(b,b.dataset.cv===scenario));
    for (const id of ['cvTotals','cvStages','cvFloor','cvReplay','cvParams','cvBridges']) el(id).replaceChildren();
    metric('cvTotals','Private gap',gap(analysis.stages[0].gap));
    metric('cvTotals','All evidence shared',gap(analysis.evidenceResidual));
    metric('cvTotals','Minimum under controls',gap(analysis.floor));
    const atlas=analysis.stages[3].atlas;
    metric('cvTotals','Joint atlas · all shared',statuses[atlas.status]);
    stages().forEach((title,k)=>{
      const b=button('',()=>choose(k)), rail=make('div'), fill=make('span');
      const point=analysis.stages[k];
      fill.style.width=100*point.gap+'%';
      rail.append(fill);
      b.append(make('span',title),rail,make('b',gap(point.gap)));
      el('cvStages').append(b);
      const row=make('div');
      row.append(make('span',title));
      for (const [i,name] of names.entries()) {
        const input=make('input');
        Object.assign(input,{type:'number',min:0,max:100,step:'any',placeholder:name});
        input.setAttribute('aria-label',title+' '+name+' (%)');
        input.oninput=readReplay;
        row.append(input);
      }
      row.append(make('span','Unknown'));
      el('cvReplay').append(row);
    });
    readReplay();
    const range=k=>{
      const xs=analysis.paths.map(r=>r.gaps[k]);
      return gap(Math.min(...xs))+' to '+gap(Math.max(...xs));
    };
    el('cvPaths').textContent='Across all six orders · after one record '+range(1)+', after two '+range(2)+
      '. All finish at '+gap(analysis.evidenceResidual)+' because the log contributions add.';
    const titles=['Neither control','Common prior','Common scale','Both controls'];
    analysis.controls.forEach((c,i)=>metric('cvFloor',titles[i],gap(c.gap)));
    el('cvFloorNote').textContent='The minimum is '+gap(analysis.floor)+' across these four choices only. Other priors, scales, evidence or interpretations might close it. No universal lower bound follows.';
    config.observers.forEach((o,i)=>{
      const box=make('div'), prefix='cv'+i;
      box.append(make('h3',names[i]));
      number(box,'Prior (%)',prefix+'prior',o.prior*100,0.01,99.99,'any');
      number(box,'Response scale',prefix+'scale',o.scale,0.01,10,'any');
      o.interpret.forEach((v,j)=>number(box,label(j)+' · log ratio',prefix+'w'+j,v,-10,10,'any'));
      o.edges.forEach((v,j)=>number(box,['U → V','V → W','U → W'][j]+' (ms)',prefix+'t'+j,v,-10000,10000,1));
      const wrap=make('label','Triple overlap'), input=make('input');
      Object.assign(input,{type:'checkbox',checked:o.face,id:prefix+'face'});
      wrap.append(input);
      box.append(wrap);
      el('cvParams').append(box);
    });
    config.bridges.forEach((v,i)=>number(el('cvBridges'),label(i)+' (ms)','cvBridge'+i,v,-10000,10000,1));
    choose(selected);
  }

  el('cvApply').onclick=()=>{
    const invalid=document.querySelector('#cvParams :invalid, #cvBridges :invalid');
    if (invalid) {invalid.reportValidity();return;}
    const num=id=>el(id).valueAsNumber;
    const next=C.defaultPair();
    next.order=config.order;
    next.observers.forEach((o,i)=>{
      const prefix='cv'+i;
      o.prior=num(prefix+'prior')/100;
      o.scale=num(prefix+'scale');
      o.interpret=letters.map((_,j)=>num(prefix+'w'+j));
      o.edges=letters.map((_,j)=>num(prefix+'t'+j));
      o.face=el(prefix+'face').checked;
    });
    next.bridges=letters.map((_,j)=>num('cvBridge'+j));
    scenario='custom';
    config=next;
    render();
    el('cvError').textContent='Custom settings applied.';
  };
  function preset(name) {
    scenario=name;
    config=C.defaultPair();
    if (name==='repair') config.bridges[2]=2;
    if (name==='local') {
      config.observers[0].face=false;
      config.observers[0].edges[2]=4;
    }
    if (name==='same') {
      const [a,b]=config.observers;
      Object.assign(b,{prior:a.prior,scale:a.scale,interpret:[...a.interpret]});
    }
    if (name==='widen') config.observers[1].interpret=[-3,0,0];
    selected=name==='widen'?1:3;
    context=name==='widen'?0:2;
    render();
  }
  document.querySelectorAll('[data-cv]').forEach(b=>b.onclick=()=>preset(b.dataset.cv));
  el('cvOrder').onchange=()=>{config.order=el('cvOrder').value;render();};
  el('rsImport').onclick=el('cvPlan').onclick=()=>{
    ResolutionView.load({observers:config.observers,bridges:analysis.stages[selected].atlas.bridges});
    location.hash='planner';
  };
  el('cvExport').onclick=()=>{
    const packet={format:'PARALLAX-008/v1',syntheticModel:true,scenario,config,selected,context,
      question:el('converge').querySelector('.intro p').textContent,names,
      units:{time:'ms',probability:'fraction',weights:'natural log likelihood ratio'},
      stages:stages(),patches,analysis,manualReadings:readings(),
      scope:'Illustrative forcing controls and finite integer atlas only. Manual readings are unverified and separate.'};
    const url=URL.createObjectURL(new Blob([JSON.stringify(packet,null,2)],{type:'application/json'}));
    const link=make('a');
    link.href=url;
    link.download='PARALLAX-008-convergence.json';
    link.click();
    setTimeout(()=>URL.revokeObjectURL(url),10000);
  };
  preset('loop');
})();
