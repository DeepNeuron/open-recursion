'use strict';

// Editorial annotations of specific public passages. A missing graph edge by
// itself never sets an outcome. null means that the question stays open.
const Prediction = (() => {
  const rounds = [
    {
      id: 'program', target: 'burchett', label: 'House exchange',
      date: '13 Nov 2024', source: 'house24',
      question: 'Where does the question come from?',
      brief: 'In 2023 David Grusch described a retrieval program. A year later, Tim Burchett asks Luis Elizondo whether he agrees. Predict the links in that exchange.',
      candidates: [
        ['Grusch’s public testimony', 'Burchett explicitly cites the earlier testimony.', 1,
          'Burchett summarizes Grusch’s testimony before asking for agreement.'],
        ['Firsthand recovery log', 'Burchett reads from a recovery log in this exchange.', 0,
          'The question refers to testimony. No recovery log is read in this passage.'],
        ['Shared underlying source', 'Both witnesses drew on the same original informant.', null,
          'Agreement and prior professional contact leave this unresolved.']
      ],
      locator: 'Burchett questioning Elizondo about Grusch’s prior testimony.',
      future: 'A public supplement to the 2024 hearing directly cites a dated recovery log as the basis for the agreement.'
    },
    {
      id: 'biology', target: 'guardian', label: 'Hearing coverage',
      date: '26 Jul 2023', source: 'guardian',
      question: 'What sits behind the headline?',
      brief: 'A live report describes alleged biological material. Predict what the update about Grusch’s answer contains and what remains unobservable.',
      candidates: [
        ['Separate observations', 'The upstream assessors examined different samples.', null,
          'The update does not resolve the assessors’ methods or the number of samples.'],
        ['Laboratory report', 'The update reproduces a laboratory result with a specimen ID.', 0,
          'The update quotes an answer and supplies no such lab record.'],
        ['Hearing answer', 'The update attributes the assessment to Grusch’s answer.', 1,
          'The coverage follows the same exchange as the hearing transcript.']
      ],
      locator: 'The Guardian live update on Grusch’s description of biological material.',
      future: 'A public House exhibit connects this testimony to an identified specimen and laboratory report.'
    },
    {
      id: 'kona', target: 'review', label: 'KONA BLUE review',
      date: '2024', source: 'kona',
      question: 'What did the review find?',
      brief: 'DHS records document a prospective program and its termination. Predict the content of AARO’s account of the proposal and alleged transfers.',
      candidates: [
        ['Material received', 'AARO reports that DHS received samples under KONA BLUE.', 0,
          'AARO explicitly reports no transfer or collection under the proposal.'],
        ['Interview accounts', 'The review traces the alleged purpose to interviews.', 1,
          'The opening describes interviewees’ accounts of the alleged compartment.'],
        ['Proposal documents', 'The review discusses a proposal that was disapproved.', 1,
          'It distinguishes prospective status from an approved program.']
      ],
      locator: 'History and Origin of KONA BLUE, opening and paragraphs on disapproval and transfers.',
      future: 'A newly public DHS inventory explicitly records receipt of a named specimen under KONA BLUE.'
    },
    {
      id: 'metal', target: 'concurrence', label: 'AARO supplement',
      date: 'Jul 2024', source: 'supplement',
      question: 'Is the next report a new experiment?',
      brief: 'Oak Ridge examined a magnesium alloy and questioned its custody history. Predict what a later AARO supplement adds in its overview.',
      candidates: [
        ['Oak Ridge measurements', 'The overview draws on the laboratory’s analysis.', 1,
          'The overview explicitly concurs with the Oak Ridge assessment.'],
        ['Earlier custody', 'The supplied metal really came from the alleged crash.', null,
          'Composition cannot resolve the missing custody history.'],
        ['Independent replication', 'The overview reports a fresh AARO laboratory replication.', 0,
          'It reports concurrence and historical context. It describes no second lab run.']
      ],
      locator: 'AARO supplement to the Oak Ridge analysis, Overview, first paragraph.',
      future: 'A new public laboratory report documents a separate measurement on a traceable subsample of this parent specimen.'
    }
  ];

  function score(round, estimates) {
    if (!Array.isArray(estimates) || estimates.length !== round.candidates.length ||
        !estimates.every(p => Number.isInteger(p) && p >= 0 && p <= 100)) {
      throw Error('Supply a percentage for every proposed link.');
    }
    const errors = [];
    round.candidates.forEach(([, , outcome], i) => {
      if (outcome === null) return;
      if (outcome !== 0 && outcome !== 1) throw Error('Invalid outcome');
      errors.push((estimates[i] / 100 - outcome) ** 2);
    });
    return {count: errors.length, brier: errors.length ?
      errors.reduce((a, b) => a + b, 0) / errors.length : null};
  }

  // Static clocks near Earth at small vertical separations in metres.
  function clock(height) { return 9.81 * height / (299792458 ** 2); }

  // q is the chance both messages use one reading, before seeing their signs.
  function posterior(q) {
    const likelihood = p => q * p + (1 - q) * p ** 2;
    const signal = 0.01 * likelihood(0.9);
    return signal / (signal + 0.99 * likelihood(0.1));
  }

  // Learn directed type frequencies exclusively from the OTHER trails.
  // The held-out ordering is editorial. This is a reconstruction baseline.
  function rank(cases, caseId, targetId) {
    const held = cases.find(c => c.id === caseId);
    const index = held.nodes.findIndex(n => n.id === targetId);
    if (index < 0 || held.nodes[index].kind === 'gap') throw Error('Invalid target');
    const kind = held.nodes[index].kind;
    const totals = new Map();
    for (const graph of cases) {
      if (graph.id === caseId) continue;
      graph.nodes.forEach((target, i) => {
        if (target.kind !== kind) return;
        const inputs = new Set(graph.edges.filter(e => e[1] === target.id).map(e => e[0]));
        for (const source of graph.nodes.slice(0, i)) {
          if (source.kind === 'gap') continue;
          const row = totals.get(source.kind) || {seen:0, linked:0};
          row.seen++;
          if (inputs.has(source.id)) row.linked++;
          totals.set(source.kind, row);
        }
      });
    }
    return held.nodes.slice(0, index).filter(n => n.kind !== 'gap').map(n => {
      const {seen, linked} = totals.get(n.kind) || {seen:0, linked:0};
      return {id:n.id, label:n.label, seen, linked, weight:(linked+1)/(seen+2)};
    }).sort((a,b) => b.weight - a.weight);
  }

  function apparent(degrees) {
    const angle = degrees * Math.PI / 180;
    return 0.99 * Math.sin(angle) / (1 - 0.99 * Math.cos(angle));
  }

  return {rounds, score, clock, posterior, rank, apparent};
})();
if (typeof module !== 'undefined') module.exports = Prediction;
