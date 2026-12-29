'use strict';
const {presets, score} = window.Benchmark;
const el = id => document.getElementById(id);
const nums = ['total','claim','base','wins','flagged'];
const radios = name => [...document.getElementsByName(name)];
const selected = name => radios(name).find(x => x.checked).value;
const fmt = n => String(Number(n.toFixed(2))).replace('-', '−');
const percent = (n, unit = '%') => (n > 0 ? '+' : '') + fmt(n) + unit;
const rate = (x,n) => fmt(100*x/n) + '%';
const range = ([lo,hi],unit) => lo === null ? 'N/A' :
  lo === hi ? percent(lo,unit) : percent(lo,unit) + ' to ' + percent(hi,unit);
let active = 0, challengeText, reportText, timer;

function load(index) {
  active = index;
  const example = presets[index];
  for (const key of nums) el(key).value = example[key];
  for (const name of ['unit','policy'])
    radios(name).forEach(x => x.checked = x.value === example[name]);
  [...el('cases').children].forEach((button,i) => button.setAttribute('aria-pressed',i===index));
  render();
}

function plot(id,total,wins,flags) {
  const grid = el(id);
  const columns = Math.ceil(Math.sqrt(total));
  grid.style.gridTemplateColumns = 'repeat(' + columns + ',1fr)';
  grid.style.gridAutoRows = '1fr';
  grid.setAttribute('aria-label', wins + ' wins, ' + (total-wins-flags) + ' failures, ' + flags + ' flagged');
  const cells = document.createDocumentFragment();
  for (let i=0; i<total; i++) {
    const cell = document.createElement('i');
    if (i < wins) cell.className = 'won';
    else if (i >= total-flags) cell.className = 'flag';
    cells.append(cell);
  }
  grid.replaceChildren(cells);
}

function render() {
  const counts = Object.fromEntries(nums.map(k => [k,el(k).valueAsNumber]));
  const {base,wins,total,flagged,claim} = counts;
  const policy = selected('policy'), unit = selected('unit');
  el('slider').max = Number.isInteger(total-wins) ? Math.min(200, Math.max(0,total-wins)) : 0;
  el('slider').value = flagged;
  let result;
  try { result = score({...counts,policy,unit}); }
  catch (e) { el('error').textContent = e.message; }
  el('error').hidden = !!result;
  el('explain').hidden = el('results').hidden = !result;
  el('challenge').disabled = !result;
  if (!result) {
    el('note').textContent = el('error').textContent;
    return;
  }
  const {n,missing,relative,points,verdict,required,fractional} = result;
  const suffix = unit === 'relative' ? '%' : ' pp';
  const rule = {
    fail:'Count flagged trials as failures in the full set.',
    exclude:'Omit flagged trials from the candidate denominator.',
    unknown:'Keep flagged trials in the total with outcomes unknown.'
  }[policy];
  const label = {match:'Matches',mismatch:'Mismatch',unresolved:'Unresolved',undefined:'Undefined'}[verdict];
  const basis = unit === 'relative' ? 'relative change' : 'change in percentage points';
  const scored = range(result[unit],suffix);
  const baseline = rate(base,total);
  const candidate = rate(wins,n) + (missing ? '–' + rate(wins+missing,n) : '');
  el('headline').textContent = percent(claim,suffix);
  el('measure').textContent = missing ? 'Possible change' : 'Scored change';
  el('gain').textContent = scored;
  el('badge').className = verdict;
  el('badge').textContent = label;
  el('leftRate').textContent = baseline;
  el('rightRate').textContent = candidate;
  el('leftTotal').textContent = base + ' of ' + total + ' wins';
  el('rightTotal').textContent = wins + ' of ' + n + (missing ? ' confirmed wins' : ' wins');
  el('results').className = policy;
  plot('left',total,base,0);
  plot('right',total,wins,flagged);
  el('flagKey').hidden = !flagged;
  el('flagText').textContent = flagged + ' ' + {fail:'flagged failures',exclude:'excluded',unknown:'unknown'}[policy];
  el('note').textContent = flagged ? rule : 'No trials are flagged. All outcomes are known.';
  let summary;
  if (verdict === 'undefined') summary = 'The baseline rate is zero, so relative change is undefined. Switch to percentage points.';
  else if (required !== null) summary = 'Exactly ' + required + ' of the ' + missing + ' unknown outcomes must be wins to reach ' +
    (wins+required) + '/' + total + ' (' + rate(wins+required,total) + '). The claim is possible and remains unverified.';
  else if (fractional) summary = 'The claimed change falls inside the range but requires a fraction of a win. No whole number of wins satisfies it.';
  else if (missing) summary = 'The exact claim falls outside the possible range, even allowing for missing outcomes.';
  else summary = 'The success rate changes from ' + baseline + ' to ' + candidate + '. That gives ' +
    range(points,' pp') + ' in percentage points' + (base ? ' and ' + range(relative,'%') + ' in relative terms.' : '.');
  if (policy === 'exclude' && flagged)
    summary += ' This comparison excludes ' + flagged + ' trials. It cannot establish the same change on the full set.';
  if (policy === 'fail' && flagged && total > flagged && base)
    summary += ' Excluding the ' + flagged + ' flagged trials instead gives ' +
      percent(100*(wins*total-base*(total-flagged))/(base*(total-flagged))) + ' relative change.';
  const steps = [
    'Baseline = ' + base + '/' + total + ' = ' + baseline,
    'Candidate = ' + wins + '/' + n + (missing ? ' to ' + (wins+missing) + '/' + n : '') + ' = ' + candidate,
    'Percentage points = 100 × (candidate − baseline) = ' + range(points,' pp'),
    'Relative change = 100 × (candidate − baseline) / baseline = ' + range(relative,'%')
  ];
  if (required !== null) steps.push('Required wins among unknowns = ' + (wins+required) + ' − ' + wins + ' = ' + required);
  steps.push('Display rounded to two decimal places where needed. The verdict uses exact counts.');
  el('summary').textContent = summary;
  el('steps').textContent = steps.join('\n');
  challengeText = 'Audit this synthetic benchmark. The claim is exactly ' + percent(claim,suffix) + ' (' + basis +
    '). Each group has ' + total + ' planned trials. Baseline wins: ' + base + '. Candidate confirmed wins: ' +
    wins + '. Flagged candidate trials: ' + flagged + '. All other outcomes are failures. ' + rule +
    ' What do the counts support? Show both denominators and identify any missing evidence.';
  reportText = [challengeText, label + '. ' + summary, ...steps].join('\n');
}

async function copy(text,success) {
  try {
    await navigator.clipboard.writeText(text);
    el('notice').textContent = success;
    clearTimeout(timer);
    timer = setTimeout(()=>el('notice').textContent='',2200);
  } catch {
    const area = el('manual').querySelector('textarea');
    area.value = text;
    el('manual').showModal();
    area.select();
  }
}

for (let a=0; a<180; a+=18) {
  const orbit = document.createElementNS('http://www.w3.org/2000/svg','ellipse');
  orbit.setAttribute('rx',19);
  orbit.setAttribute('ry',7);
  orbit.setAttribute('transform','rotate('+a+')');
  el('mark').append(orbit);
}
presets.forEach(({name},i)=>{
  const btn = document.createElement('button');
  btn.textContent = name;
  btn.onclick = () => load(i);
  el('cases').append(btn);
});
document.querySelector('.controls').addEventListener('input',event=>{
  if (event.target.id === 'slider') el('flagged').value = event.target.value;
  render();
});
el('about').onclick = () => el('guide').showModal();
el('challenge').onclick = () => copy(challengeText,'Challenge copied');
el('report').onclick = () => copy(reportText,'Result copied');
el('resetCase').onclick = () => load(active);
load(0);
