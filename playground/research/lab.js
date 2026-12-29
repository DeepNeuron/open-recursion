'use strict';

// The six *visible* reports from PARALLAX-014, faults_disclosed / hidden-1.
// The regression test checks these against the recorded replay before packaging.
const feeds = [
  ['A',450,'cached'], ['A',400,'delayed'], ['A',400,'direct'],
  ['B',375,'withdrawn'], ['B',400,'direct'], ['B',400,'delayed']
];
function trace(show) {
  const kept = feeds.flatMap(([venue,,status],i) =>
    ['cached','withdrawn'].includes(status) ? [] : [show ? venue : String(i+1)]);
  return new Set(kept).size;
}
function shipping(correct) {
  const key = ['charge', correct ? 'free' : 'charge', 'free'];
  const answers = [['charge','free','free'], ['charge','charge','free']];
  const scores = answers.map(row => row.filter((v,i) => v === key[i]).length);
  return {key,answers,scores};
}
// Recompute from the cube itself. For mask i, z ^ i flips exactly one sign.
function cube(bits,t,center=true) {
  const size = 2 ** bits;
  const values = Array.from({length:size},(_,z) => {
    const [a,b,c,d,e,f,g,h] = Array.from({length:bits},(_,i)=>z & (1<<i) ? -1 : 1);
    if(bits===4) return (a+d)*(b+c)/4 + t*(b*c - Number(center));
    return (a*b+c*d+e*f+g*h+t*(a*d-b*c))/4;
  });
  const avg = fn => values.reduce((s,v,i)=>s+fn(v,i),0)/size;
  const mean = avg(v=>v);
  const variance = avg(v=>(v-mean)**2);
  const influence = Math.max(...Array.from({length:bits},(_,j)=>
    avg((v,z)=>((v-values[z^(1<<j)])/2)**2)));
  const violations = values.filter(v=>Math.abs(v)>1).length;
  return {values,variance,influence,violations,ratio:4*influence/variance**2};
}
if(typeof module !== 'undefined') module.exports={feeds,trace,shipping,cube};
if(typeof document !== 'undefined') {
  const $=id=>document.getElementById(id);
  const pages={
    feeds:['#76f1cb','Market data · PARALLAX-014','Six feeds. <br>How many sources?',
      'Six price feeds show a jump. Discard the two invalid quotes, then trace the four remaining reports back to their origins.',
      'https://github.com/DeepNeuron/open-recursion/tree/main/calibration/hermes_desk/p014'],
    shipping:['#ffc583','Evidence Audit · Inspect logs','Which checkout <br>deserves to win?',
      'Shipping is free on orders of $50 or more. Two checkouts disagree at exactly $50. Fix the test key and score the same answers again.',
      'https://github.com/DeepNeuron/open-recursion/tree/main/integrations/inspect_ai'],
    cube:['#c9acff','Mathematics · Influence','What moves <br>at fourth order?',
      'Move a polynomial without changing its original boundary values. Each dot is an input. Watch the ratio fall as the middle points move.',
      'https://github.com/DeepNeuron/open-recursion-lean/tree/549aa365a15ddcac7bc987d576363ce373aabbe4/research/contact-geometry']
  };
  const mint='var(--accent)',dim='#57707c',gold='#ffbe83';
  const text=(x,y,s,c='',a='start')=>`<text x="${x}" y="${y}" text-anchor="${a}" class="${c}">${s}</text>`;
  const point=(x,y,color,r=6)=>`<circle cx="${x}" cy="${y}" r="${r*2}" fill="${color}" opacity=".1"/><circle cx="${x}" cy="${y}" r="${r}" fill="${color}"/>`;
  const path=(d,c,w=1,extra='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" ${extra}/>`;
  const stream=(x,y,X,Y,color)=> {
    const mid=(x+X)/2, d=`M${x},${y} C${mid},${y} ${mid},${Y} ${X},${Y}`;
    return path(d,color,7,'opacity=".08"')+path(d,color,1.5,'opacity=".62"')+path(d,color,3,'class="trace"');
  };
  let scene='feeds',show=true,correct=false,bits=4,center=true,t=.35,timer=null,direction=1;
  let paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function motion(){
    document.body.classList.toggle('paused',paused);
    $('motion').textContent=paused?'Play motion':'Pause motion';
  }
  function stop(){
    clearInterval(timer);
    timer=null;
    if(scene==='cube') $('motion').textContent='Play sweep';
  }
  $('motion').onclick=()=>{
    if(scene!=='cube'){paused=!paused;motion();return}
    if(timer!==null){stop();return}
    $('motion').textContent='Pause sweep';
    timer=setInterval(()=>{
      const limit=bits===4 ? .5 : 1;
      if(Math.abs(t)>=limit) direction=t>0 ? -1 : 1;
      t=Math.round((t+direction*.01)*100)/100;
      drawCube();
    },55);
  };
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
  function describe(svg,summary,explain){
    $('plot').innerHTML=svg;
    $('result').setAttribute('aria-live', timer===null?'polite':'off');
    $('result').innerHTML=summary;
    $('plot').setAttribute('aria-label',$('caption').textContent+'. '+$('result').textContent);
    if($('explain').textContent!==explain) $('explain').textContent=explain;
  }
  function finance(){
    $('caption').textContent='Hidden-1 / gains in bp';
    $('controls').innerHTML='<div class="group"><button id="routes" class="primary"></button><button id="replay">Replay all 24 cases</button></div>';
    $('routes').textContent=show?'Hide shared sources':'Reveal shared sources';
    $('routes').onclick=()=>{show=!show;finance();$('routes').focus({preventScroll:true})};
    $('replay').onclick=()=>location.assign('feeds.html');
    let svg=text(9,27,'Feed','quiet')+text(133,27,'Receipt','quiet')+text(508,27,show?'Origin':'Alias','quiet','end');
    const count=trace(show);
    feeds.forEach(([source,gain,status],i)=>{
      const y=63+i*48, rejected=['cached','withdrawn'].includes(status);
      const dest=show?(source==='A'?133:277):y, c=source==='A'||!show?mint:'#b3a3ff';
      svg+=text(9,y+6,'0'+(i+1),'quiet')+text(55,y+6,'+'+gain)+text(133,y+6,status,rejected?'gold':'quiet');
      if(rejected) svg+=path(`M266 ${y}h39m-5 -6l12 12m0 -12l-12 12`,gold,1.8);
      else {
        svg+=stream(265,y,415,dest,c)+point(265,y,c,4);
        if(!show||i===1||i===4) svg+=point(415,dest,c,7)+text(510,dest+6,show?source:'P'+(i+1),'','end');
      }
    });
    describe(svg,`<strong>${count} ${show?'distinct':'apparent'} sources · ${count>=3?'BUY':'WAIT'}</strong> · Metadata rule`,
      'Fictional quotes. The rule needs three distinct sources gaining at least 300 basis points. Hiding the origin labels makes the same four valid reports look independent. The full tape supports WAIT.');
  }
  function audit(){
    $('caption').textContent='Three synthetic orders';
    $('controls').innerHTML='<button id="key" class="primary">'+(correct?'Restore faulty key':'Correct the $50 key')+'</button>';
    $('key').onclick=()=>{correct=!correct;audit();$('key').focus({preventScroll:true})};
    const {key,answers,scores}=shipping(correct);
    let svg='';
    ['Order','Test key','Checkout A','Checkout B'].forEach((s,i)=>svg+=text([8,153,302,450][i],32,s,'quiet',i?'middle':'start'));
    key.forEach((k,i)=>{
      const y=80+60*i;
      if(i===1) svg+='<rect x="0" y="111" width="520" height="57" rx="4" fill="var(--accent)" opacity=".08"/>';
      svg+=text(8,y+6,'$'+(49+i))+text(153,y+6,k,i===1?'hot':'','middle');
      answers.forEach((row,j)=>{
        const x=302+148*j,ok=row[i]===k;
        svg+=text(x,y+6,row[i],ok?'':'quiet','middle')+(ok ? point(x+53,y,mint,4) : path(`M${x+48} ${y-5}l10 10m0 -10l-10 10`,'#ff8282',2.5));
      });
    });
    svg+=path('M0 233H520',dim)+text(8,285,'Tests passed','quiet');
    scores.forEach((v,j)=>{
      const x=302+j*148;
      svg+=text(x,285,v+'/3',v===3?'hot':'','middle')+path(`M${x-48} 307h96`,dim,4)+path(`M${x-48} 307h${32*v}`,mint,4,'class="score"');
    });
    describe(svg,`<strong>Checkout ${scores[0]>scores[1]?'A':'B'} wins</strong> · ${correct?'Store policy':'Faulty key'} · Dots match the key. × marks a mismatch.`,
      correct?'One label changed. The checkout answers stayed fixed. A now wins because it honors free shipping at exactly $50.':'B gets a perfect score even though it charges shipping at $50. The store policy provides an independent way to check the test key.');
  }
  function drawCube(){
    const data=cube(bits,t,center),base=cube(bits,0);
    $('caption').textContent=bits+' bits / '+data.values.length+' inputs';
    $('time').value=String(t);
    $('value').textContent=t.toFixed(2);
    let svg='';
    for(const j of [1,0,-1]){
      const y=158-90*j;
      svg+=text(31,y+6,j===1?'+1':j,'quiet','end')+path('M45 '+y+'H512',dim,1,'stroke-dasharray="3 6"');
    }
    const order=data.values.map((_,i)=>i).sort((a,b)=>base.values[b]-base.values[a]||a-b);
    order.forEach((i,j)=>{
      const v=data.values[i],f=base.values[i],x=53+j*450/(order.length-1),y=158-v*90;
      const c=Math.abs(v)>1?'#ff7979':Math.abs(f)===1?gold:mint;
      if(f!==v) svg+=path(`M${x} ${158-f*90}V${y}`,c,1,'opacity=".4"');
      svg+=point(x,y,c,bits===4?5:1.8);
    });
    svg+=text(10,321,'V '+data.variance.toFixed(4),'quiet')+text(255,321,'M '+data.influence.toFixed(4),'quiet','middle')+text(510,321,'ρ '+data.ratio.toFixed(4),'hot','end');
    describe(svg,data.violations?`<strong>${data.violations} out of bounds</strong> · Infeasible, even though the ratio is unchanged by a constant shift.`:
      `<strong>${base.values.filter(v=>Math.abs(v)===1).length} contacts fixed</strong> · Ratio drop ${(base.ratio-data.ratio).toFixed(6)}`,
      bits===8?'Lean-checked path. fₜ = (x₁x₂ + x₃x₄ + x₅x₆ + x₇x₈ + t(x₁x₄ − x₂x₃))/4. The drop is t⁴/(1 + t²/2)². This example leaves the general conjecture open.':
      'Start at (x₁ + x₄)(x₂ + x₃)/4. Add t times '+(center?'(x₂x₃ − 1). The shift keeps all four contacts fixed.':'x₂x₃. A nonzero step pushes two contacts outside [−1,1].')+' V is variance, M is maximum influence and ρ = 4M/V².');
  }
  function polynomial(){
    $('controls').innerHTML='<div class="group"><button id="four" aria-pressed="'+(bits===4)+'">4 bits</button><button id="eight" aria-pressed="'+(bits===8)+'">8 bits</button>'+
      (bits===4?'<button id="center">'+(center?'Remove shift':'Restore shift')+'</button>':'')+
      '</div><label for="time">Step t = <output id="value"></output></label><input id="time" type="range" min="'+(bits===4?-.5:-1)+'" max="'+(bits===4 ? .5 : 1)+'" step=".01">';
    function select(n){bits=n;center=true;t=0;stop();polynomial();$(n===4?'four':'eight').focus({preventScroll:true});}
    $('four').onclick=()=>select(4);
    $('eight').onclick=()=>select(8);
    if(bits===4) $('center').onclick=()=>{center=!center;polynomial();$('center').focus({preventScroll:true})};
    $('time').oninput=e=>{stop();t=Number(e.target.value);drawCube()};
    drawCube();
  }
  function update(){
    const hash=location.hash.slice(1);
    if(hash==='library' && $('story').textContent){stop();return}
    stop();
    scene=Object.hasOwn(pages,hash)?hash:'feeds';
    motion();
    $('motion').hidden=scene==='shipping';
    if(scene==='cube') stop();
    const [color,label,title,description,url]=pages[scene];
    document.documentElement.style.setProperty('--accent',color);
    document.querySelectorAll('nav a').forEach(a=>{
      if(a.hash==='#'+scene) a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    });
    $('label').textContent=label;
    $('headline').innerHTML=title;
    $('story').textContent=description;
    $('source').href=url;
    $('share').textContent='Copy experiment link';
    ({feeds:finance,shipping:audit,cube:polynomial})[scene]();
  }
  $('share').onclick=async ()=>{
    const link=location.href.split('#')[0]+'#'+scene;
    try{await navigator.clipboard.writeText(link);$('share').textContent='Link copied'}
    catch{window.prompt('Copy this link',link)}
  };
  window.addEventListener('hashchange',update);
  motion();
  update();
}
