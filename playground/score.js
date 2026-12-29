// Equal-sized synthetic cohorts, a fully observed baseline and an integer claim.
// Keep products integral until display. Limits below keep them within safe integers.
(function (root) {
  'use strict';
  const presets = [
    { name: 'Timeouts', total: 100, base: 50, wins: 56, flagged: 20, policy: 'fail', claim: 40, unit: 'relative' },
    { name: 'Missing data', total: 120, base: 60, wins: 72, flagged: 24, policy: 'unknown', claim: 50, unit: 'relative' },
    { name: 'Wrong units', total: 100, base: 50, wins: 70, flagged: 0, policy: 'fail', claim: 40, unit: 'points' },
    { name: 'Control', total: 100, base: 50, wins: 70, flagged: 0, policy: 'fail', claim: 40, unit: 'relative' }
  ];
  function score({total, base, wins, flagged, policy, claim, unit}) {
    if (![total, base, wins, flagged, claim].every(Number.isInteger))
      throw Error('Enter whole numbers in every field.');
    if (total < 1 || total > 200) throw Error('Use 1 to 200 trials per group.');
    if (base < 0 || base > total || wins < 0 || wins > total)
      throw Error('Success counts must be between zero and the trial count.');
    if (flagged < 0 || flagged + wins > total)
      throw Error('Candidate successes plus flagged trials cannot exceed the trial count.');
    if (Math.abs(claim) > 20000) throw Error('Use a claim between −20,000 and 20,000.');
    if (!['fail','unknown','exclude'].includes(policy) || !['relative','points'].includes(unit))
      throw Error('Choose a scoring rule and a unit.');
    const n = policy === 'exclude' ? total - flagged : total;
    if (!n) throw Error('Excluding all trials leaves no candidate rate.');
    const missing = policy === 'unknown' ? flagged : 0;
    // x successes satisfy the claim iff x * 100 * total equals target.
    const scale = unit === 'relative' ? base : total;
    const target = n * (100 * base + claim * scale);
    const step = 100 * total;
    const possible = target % step === 0 && target >= wins * step && target <= (wins + missing) * step;
    const change = (x, d) => d ? 100 * (x * total - base * n) / (n * d) : null;
    const interval = d => [change(wins,d), change(wins + missing,d)];
    return {
      n, missing, points: interval(total), relative: interval(base),
      verdict: !scale ? 'undefined' : !possible ? 'mismatch' : missing ? 'unresolved' : 'match',
      required: scale && missing && possible ? target / step - wins : null,
      fractional: !!scale && target % step !== 0 && target > wins * step && target < (wins + missing) * step
    };
  }
  if (typeof module !== 'undefined') module.exports = {score, presets};
  else root.Benchmark = {score, presets};
})(globalThis);
