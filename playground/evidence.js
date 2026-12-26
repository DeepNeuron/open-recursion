'use strict';

// The first run is the editable Timeouts case. Keep the invented rerun separate.
const benchmark = typeof module === 'undefined' ? window.Benchmark : require('./score.js');
const timeout = benchmark.presets.find(p => p.name === 'Timeouts');
const runs = [
  {...timeout, id: 17},
  {...timeout, id: 18, wins: 63, flagged: 10}
];
const rounds = [
  {
    title: 'Two reviews, one run?',
    prompt: 'Two reviewers agree on a 40% gain. Inspect their sources.',
    runs: [runs[0]],
    question: 'How many independent reruns do the notes document?',
    choices: ['Two reruns', 'One rerun', 'Zero documented reruns'],
    answer: 2,
    finding: 'Neither review documents a new execution.',
    reason: 'One checked arithmetic and the other checked a link. Both relied on the same dashboard, which dropped timeouts.',
    next: 'Would a second run settle it?',
    action: 'Try a second run →'
  },
  {
    title: 'Two runs, same result?',
    prompt: 'A second team ran the test again. Both dashboards show a 40% gain.',
    runs,
    question: 'Do the two runs establish the claimed gain?',
    choices: ['Yes, the gains match', 'No, check the shared scorer', 'No, the run IDs match'],
    answer: 1,
    finding: 'Both runs used scorer v1.',
    reason: 'Different executions can share a scoring error. The dashboard excludes timeouts from both denominators.',
    next: 'Ask someone to rescore the raw trials against the plan before seeing the verdicts. That checks scoring. A fresh execution checks repeatability.',
    action: 'Start over'
  }
];

function measure(run, policy) {
  const {n, relative} = benchmark.score({...run, policy});
  return {n, rate: 100 * run.wins / n, gain: relative[0]};
}

if (typeof module !== 'undefined') module.exports = {rounds, measure};
else start();

function start() {
  const el = id => document.getElementById(id);
  const pressed = (button, value) => button.setAttribute('aria-pressed', value);
  const paragraph = text => {
    const p = document.createElement('p');
    p.textContent = text;
    return p;
  };

  function card(run) {
    const {id, wins, total, flagged} = run;
    const fragment = el('run').content.cloneNode(true);
    fragment.querySelector('h2').textContent = 'Run ' + id;
    fragment.querySelector('code').textContent = 'suite-b/run-' + id;
    fragment.querySelector('strong').textContent = '+' + measure(run, 'exclude').gain + '%';
    const strip = fragment.querySelector('.strip');
    for (let i = 0; i < total; i++) {
      const cell = document.createElement('i');
      if (i < wins) cell.className = 'won';
      else if (i >= total - flagged) cell.className = 'flag';
      strip.append(cell);
    }
    fragment.querySelector('p').textContent =
      wins + ' passes · ' + (total - wins - flagged) + ' failures · ' + flagged + ' timeouts';
    return fragment;
  }

  function calculate(round, plan) {
    pressed(el('dashboard'), !plan);
    pressed(el('plan'), plan);
    el('cards').classList.toggle('exclude', !plan);
    const rows = round.runs.map(run => {
      const {n, rate, gain} = measure(run, plan ? 'fail' : 'exclude');
      const p = paragraph('Run ' + run.id + ' · ' + run.wins + '/' + n + ' = ' + rate + '% → ');
      const b = document.createElement('b');
      b.textContent = '+' + gain + '% relative gain';
      p.append(b);
      return p;
    });
    const note = plan ? 'Striped timeouts count as failures.' : 'Outlined timeouts are excluded.';
    el('calc').replaceChildren(...rows, paragraph(note + ' Relative gain = (pass rate ÷ 50% − 1) × 100.'));
  }

  function show(index) {
    const round = rounds[index];
    pressed(el('one'), index === 0);
    pressed(el('two'), index === 1);
    el('title').textContent = round.title;
    el('prompt').textContent = round.prompt;
    el('cards').classList.remove('exclude');
    el('cards').replaceChildren(...round.runs.map(card));
    if (index === 0) el('cards').append(el('reviews').content.cloneNode(true));
    el('question').textContent = round.question;
    el('result').hidden = true;
    el('choices').replaceChildren();
    round.choices.forEach((label, i) => {
      const button = document.createElement('button');
      button.textContent = label;
      button.onclick = () => {
        for (const option of el('choices').children) pressed(option, option === button);
        const correct = i === round.answer;
        el('result').hidden = false;
        el('feedback').classList.toggle('retry', !correct);
        el('feedback').textContent = (correct ? 'Exactly. ' : 'Take another look. ') + round.finding;
        el('reason').textContent = round.reason;
        el('next').textContent = round.next;
        el('again').textContent = round.action;
        calculate(round, true);
        el('feedback').scrollIntoView({block: 'nearest'});
      };
      el('choices').append(button);
    });
    el('dashboard').onclick = () => calculate(round, false);
    el('plan').onclick = () => calculate(round, true);
    el('again').onclick = () => {
      show(1 - index);
      el('title').focus();
      el('title').scrollIntoView({block: 'start'});
    };
  }

  el('one').onclick = () => show(0);
  el('two').onclick = () => show(1);
  show(0);
}
