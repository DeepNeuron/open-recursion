'use strict';

// PARALLAX-003. Finite synthetic counterfactuals, no witness or entity inference.
const Field = (() => {
  const models = [
    ['steady', 'Steady emission', '11', 'yes', 'none',
      'Both stations receive the feature in both windows. Public silence can still arise after collection.'],
    ['path', 'Passive path loss', '11', 'yes', 'none',
      'A local obstruction removes the second feature on path A only. A separate path B retains it.'],
    ['outage', 'Receiver outage', '11', 'yes', 'none',
      'The feature arrives at A but A loses coverage in window two. Its second reading is missing.'],
    ['local', 'Local interference', '00', 'no', 'none',
      'A local artifact creates a first detection at A only. No source feature or associated infrared excess is stipulated.'],
    ['pause', 'Routine pause', '10', 'yes', 'schedule',
      'A scheduled pause stops the feature in both views. A complete source log records the schedule.'],
    ['active', 'Active signature reduction', '10', 'yes', 'reduction',
      'A deliberate source-side change reduces the feature below threshold. This narrow model predicts an explicit reduction directive in a complete, authenticated log.']
  ].map(([id, name, emission, infrared, audit, description]) =>
    ({id, name, emission, infrared, audit, description}));

  const access = {any:'Unknown access', direct:'Source + readings', raw:'Readings only',
    brief:'Summary only', closed:'No access'};
  const sourceLog = {trusted:'Complete, authenticated', opaque:'Cannot verify decisions',
    any:'Unknown verifiability'};
  const lineage = {any:'Unknown lineage', separate:'Two acquisitions', copy:'B copies A'};
  const reports = {any:'Unspecified', hit:'Detected', clear:'Covered, no detection',
    gap:'Coverage gap', ambiguous:'Timing lost', withheld:'No report'};
  const log = {none:'Neither entry', schedule:'Routine schedule', reduction:'Reduction directive',
    unavailable:'Log unavailable'};
  const readings = {'00':'− −', '10':'+ −', '11':'+ +', '1?':'+ ?'};
  const checks = {
    rawB: ['B · Inspect the two readings', readings, 'Require both window IDs and the coverage flags on the record supplied to B.'],
    lineage: ['A ↔ B · Trace acquisition IDs', {copy:'Copied', separate:'Separate'}, 'Check the original acquisition manifests and derivation chain. Different report IDs alone do not resolve lineage.'],
    rawA: ['A · Inspect the two readings', readings, 'Check the original two-window instrument record and calibration flags.'],
    infrared: ['Physical · Test infrared excess', {yes:'Excess', no:'No excess'}, 'Use a separate, calibrated observation with a specified baseline and limits. Exclude ordinary backgrounds before assigning origin.'],
    auditA: ['A · Check source log access', log, 'Check the authorized access record and, if available, a complete authenticated log tied to the two windows.'],
    auditB: ['B · Check source log access', log, 'Apply the same completeness and origin checks to B. A missing citation does not establish denied access.'],
    reportB: ['Publication · Read report B', Object.fromEntries(Object.entries(reports).slice(1)), 'Inspect the final release for the selected window, including an explicit coverage or withholding notice.']
  };
  const start = {a:'raw', b:'brief', lineage:'any', reportA:'clear', reportB:'any'};
  const values = obj => Object.keys(obj).filter(k => k !== 'any');
  const options = (map, key) => {
    if (!Object.hasOwn(map,key)) throw Error('Invalid field setting');
    return key === 'any' ? values(map) : [key];
  };
  const unique = xs => [...new Set(xs)];

  function transport(pair, permission, audit) {
    if (!Object.hasOwn(readings,pair) || !values(access).includes(permission))
      throw Error('Invalid transport');
    const late = {'1':'hit','0':'clear','?':'gap'}[pair[1]];
    const summary = pair.includes('1') ? 'Any hit' : 'No hit';
    const brief = summary === 'Any hit' ? 'ambiguous' : 'clear';
    const closed = permission === 'closed';
    return {
      view: closed ? 'Sealed' : permission === 'brief' ? summary : readings[pair],
      report: closed ? 'withheld' : permission === 'brief' ? brief : late,
      audit: permission === 'direct' ? audit : 'unavailable'
    };
  }

  // Enumerate possible paths without assigning distributions over settings.
  function enumerate(config) {
    const aa = options(access,config.a), bb = options(access,config.b);
    const routes = options(lineage,config.lineage);
    const logs = options(sourceLog,config.sourceLog ?? 'trusted');
    options(reports,config.reportA);
    options(reports,config.reportB);
    const rows = [];
    for (const model of models) {
      const {id, emission, infrared, audit} = model;
      const arrivalA = id === 'path' ? '10' : emission;
      const rawA = id === 'outage' ? '1?' : id === 'local' ? '10' : arrivalA;
      for (const route of routes) {
        const rawB = route === 'copy' ? rawA : emission;
        for (const a of aa) for (const b of bb) for (const sourceLog of logs) {
          const entry = sourceLog === 'trusted' ? audit : 'unavailable';
          const A = transport(rawA,a,entry), B = transport(rawB,b,entry);
          rows.push({id, emission, infrared, lineage:route, sourceLog, arrivalA,
            arrivalB:route === 'copy' ? 'copy' : emission, rawA, rawB, a, b,
            viewA:A.view, viewB:B.view, auditA:A.audit, auditB:B.audit,
            reportA:A.report, reportB:B.report});
        }
      }
    }
    return rows;
  }

  function match(rows, filters) {
    for (const [key, value] of Object.entries(filters)) {
      if (!Object.hasOwn(checks,key) && key !== 'reportA') throw Error('Invalid observation');
      const labels = key === 'reportA' ? reports : checks[key][1];
      if (value !== 'any' && !Object.hasOwn(labels,value)) throw Error('Invalid outcome');
    }
    return rows.filter(row => Object.entries(filters).every(([key, value]) =>
      value === 'any' || row[key] === value));
  }

  function analyze(config) {
    const rows = enumerate(config);
    const reportsOnly = match(rows, {reportA:config.reportA, reportB:config.reportB});
    if (!config.prior) return reportsOnly;
    const {key, outcome} = config.prior;
    if (!Object.hasOwn(checks,key)) throw Error('Invalid prior check');
    return match(reportsOnly, {[key]:outcome});
  }

  function predictions(rows, key) {
    if (!Object.hasOwn(checks,key)) throw Error('Unknown check');
    const matrix = models.map(m => ({
      id:m.id, name:m.name,
      outcomes:unique(rows.filter(row => row.id === m.id).map(row => row[key])).sort()
    }));
    const live = matrix.filter(m => m.outcomes.length);
    const possible = unique(live.flatMap(m => m.outcomes));
    const counts = possible.map(x => live.filter(m => m.outcomes.includes(x)).length);
    return {matrix, live:live.length, possible,
      guaranteed:live.length ? live.length - Math.max(...counts) : null};
  }

  function freeze(config, lens, key, now) {
    const rows = analyze(config);
    if (!rows.length) throw Error('No compatible scenarios');
    return {
      format:'PARALLAX-003/v1', generatedUTC:now, synthetic:true,
      assumptions:structuredClone(config), lens, check:key, test:checks[key][0],
      resolutionRule:checks[key][2], outcomeKey:checks[key][1],
      predictions:predictions(rows,key).matrix, paths:rows,
      scope:'Conditional toy predictions. No probabilities or attribution. A local clock is not proof of priority.'
    };
  }
  // Two fixed operations. Select the late window and compress a record to
  // "any hit". Compressing first loses time localization. Compare at A.
  function orderTest(first, second) {
    function paths(id) {
      const raw = enumerate({...start,lineage:'separate'}).find(r => r.id === id).rawA;
      return {raw, selectFirst:transport(raw,'raw','none').report,
        compressFirst:transport(raw,'brief','none').report};
    }
    return [paths(first), paths(second)];
  }

  // Numerical illustration of the restricted spin model at b39b6fa.
  // Active right-handed rotations. Each character is one chronological step.
  function spinDistanceSquared(word) {
    if (!/^[AB]{1,9}$/.test(word)) throw Error('Use 1–9 operations');
    const rotate = sign => {
      let x = 0, y = 0, z = 1;
      const s = Math.sqrt(3)/2;
      for (const op of word) {
        if (op === 'A') [x,z] = [x/2+s*z, -s*x+z/2];
        else [x,y] = [-sign*y, sign*x];
      }
      return [x,y,z];
    };
    const plus = rotate(1), minus = rotate(-1);
    return plus.reduce((sum,v,i) => sum + (v-minus[i])**2, 0) / 4;
  }

  return {models, access, sourceLog, lineage, reports, log, checks, readings, start, transport,
    orderTest, spinDistanceSquared,
    enumerate, analyze, predictions, match, freeze, unique};
})();
if (typeof module !== 'undefined') module.exports = Field;
