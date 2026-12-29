'use strict';

// PARALLAX-008. Three physical contexts per observer. The declared nerve
// has two local triangles and at most three cross edges, no mixed faces.
const Convergence = (() => {
  const permutations = ['012','021','102','120','201','210'];
  const triples = xs=>Array.isArray(xs) && xs.length===3;
  const shift = x=>Number.isInteger(x) && Math.abs(x)<=10000;
  const finite = x=>Number.isFinite(x) && Math.abs(x)<=10;
  const defaultPair = () => ({
    observers:[
      {prior:0.6,scale:1.1,interpret:[1.4,-0.5,0.6],edges:[2,3,5],face:true},
      {prior:0.3,scale:0.8,interpret:[0.8,-1.2,0.4],edges:[-1,4,3],face:true}
    ],
    // Origins A=(0,2,5), B=(0,-1,3). A common offset of 4 needs (4,1,2).
    bridges:[4,1,3], order:'012'
  });

  function local({edges,face}) {
    if (!triples(edges) || !edges.every(shift) || typeof face!=='boolean')
      throw Error('Three integer transitions and a face declaration are required.');
    const [uv,vw,uw] = edges;
    const period = uv+vw-uw;
    return {edges:[...edges],face,period,rank:face?0:1,
      status:period ? (face?'not-a-cocycle':'obstructed') : 'glues',
      origins:period ? null : [0,uv,uv+vw]};
  }

  function glue(observers,bridges) {
    if (!Array.isArray(observers) || observers.length!==2 || !triples(bridges) ||
        !bridges.every(t=>t===null || shift(t))) throw Error('Invalid two-observer atlas.');
    const charts = observers.map(local);
    const active = bridges.flatMap((t,i)=>t===null ? [] : [i]);
    const rank = charts[0].rank+charts[1].rank+Math.max(0,active.length-1);
    const report = {charts,bridges:[...bridges],rank,components:active.length ? 1 : 2,
      offsets:[],cycles:[],origins:null,minBridgeEdit:null};
    if (charts.some(c=>c.status==='not-a-cocycle')) return {...report,status:'not-a-cocycle'};
    if (charts.some(c=>c.status==='obstructed')) return {...report,status:'obstructed'};
    if (!active.length) return {...report,status:'disconnected'};
    const [a,b] = charts.map(c=>c.origins);
    // An offset d between local roots is feasible iff every visible bridge demands d.
    report.offsets = active.map(i=>({i,d:bridges[i]+a[i]-b[i]}));
    const [first,...rest] = report.offsets;
    report.cycles = rest.map(({i,d})=>({from:first.i,to:i,residual:d-first.d}));
    if (rest.length) {
      const sorted = report.offsets.map(o=>o.d).sort((x,y)=>x-y);
      const median = sorted[Math.floor(sorted.length/2)];
      report.minBridgeEdit = sorted.reduce((n,d)=>n+Math.abs(d-median),0);
    }
    if (report.cycles.some(c=>c.residual)) return {...report,status:'obstructed'};
    report.origins = [a,b.map(x=>x+first.d)];
    return {...report,status:'glues'};
  }

  function reconstruct(config) {
    const {observers,bridges,order} = config;
    glue(observers,bridges);
    if (!bridges.every(shift) || !permutations.includes(order)) throw Error('Invalid sharing order or bridge.');
    for (const o of observers) {
      if (!Number.isFinite(o.prior) || o.prior<=0 || o.prior>=1 || !finite(o.scale) ||
          o.scale<=0 || !triples(o.interpret) || !o.interpret.every(finite))
        throw Error('Invalid observer probabilities or evidence weights.');
    }
    const common = observers[0].interpret.map((x,i)=>(x+observers[1].interpret[i])/2);
    function stage(sequence,k,alignPrior=k>=4,alignScale=k>=5) {
      const shared = Array.from(sequence.slice(0,Math.min(k,3)),Number);
      const visible = observers.map((_,side)=>[0,1,2].filter(i=>shared.includes(i) || (i===1 ? 1 : 0)===side));
      const p = observers.map((o,side)=>{
        const prior = alignPrior ? 0.5 : o.prior;
        const scale = alignScale ? 1 : o.scale;
        const weights = k>=6 ? common : o.interpret;
        const sum = visible[side].reduce((v,i)=>v+weights[i],0);
        return 1/(1+Math.exp(-(Math.log(prior/(1-prior))+scale*sum)));
      });
      return {k,shared,visible,p,gap:Math.abs(p[0]-p[1]),signed:p[0]-p[1]};
    }
    const stages = Array.from({length:7},(_,k)=>{
      const row = stage(order,k);
      const atlas = glue(observers,bridges.map((t,i)=>row.shared.includes(i)?t:null));
      return {...row,atlas};
    });
    const paths = permutations.map(sequence=>({sequence,gaps:[0,1,2,3].map(k=>stage(sequence,k).gap)}));
    // Enumerate the complete declared control set while keeping interpretation personal.
    const controls = [[false,false],[true,false],[false,true],[true,true]].map(([prior,scale])=>{
      const {gap,p} = stage(order,3,prior,scale);
      return {prior,scale,gap,p};
    });
    const floor = Math.min(...controls.map(c=>c.gap));
    return {stages,paths,controls,floor,evidenceResidual:stages[3].gap,change:stages[3].gap-stages[0].gap,
      modelResidual:stages[6].gap};
  }
  function measured(pairs) {
    if (!Array.isArray(pairs) || pairs.length!==7) throw Error('Expected seven stages.');
    return pairs.map(pair=>{
      if (!Array.isArray(pair) || pair.length!==2 ||
          !pair.every(x=>x===null || (Number.isFinite(x) && x>=0 && x<=1))) throw Error('Invalid reading.');
      return {p:[...pair],gap:pair.includes(null)?null:Math.abs(pair[0]-pair[1])};
    });
  }
  return {defaultPair,permutations,glue,reconstruct,measured};
})();
if (typeof module !== 'undefined') module.exports = Convergence;
