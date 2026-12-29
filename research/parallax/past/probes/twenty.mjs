// Node 24. Arguments are the original and proposed create-run-agent.tool.ts.
import { readFileSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';

function load(path, hash) {
  const src = readFileSync(path, 'utf8');
  assert.equal(createHash('sha1').update('blob '+Buffer.byteLength(src)+'\0'+src).digest('hex'), hash);
  // Extract only the execute closure. Skip imports, schema, and description.
  const body = src.slice(src.indexOf('execute: async') + 9, src.lastIndexOf(',\n});'));
  const js = stripTypeScriptTypes('const execute = ' + body);
  return Function('waitSlot', 'agents', 'startRun', 'buildSecondWaitRefusalOutput',
                  'buildWaitPendingOutput', js + '\nreturn execute');
}

for (const [index, hash] of ['63e63999584355ca2cea4300a3fa1e713f2f8063',
                             '6d60ea0274aafba6dc02c5b1a8c20e6103fbe53b'].entries()) {
  const make = load(process.argv[2 + index], hash);
  for (const failure of ['none', 'before-enqueue', 'lost-ack']) {
    const slot = {isTaken: false}, calls = [], jobs = [];
    const gate = Promise.withResolvers();
    const execute = make(slot, [{id:'A'}, {id:'B'}], async ({agentId}) => {
      calls.push(agentId);
      if (agentId === 'A') await gate.promise;
      if (agentId === 'A' && failure === 'before-enqueue') throw Error('start failed');
      jobs.push(agentId);
      if (agentId === 'A' && failure === 'lost-ack') throw Error('unknown status');
      return {runId:agentId, threadId:'T'};
    }, () => 'busy', x => x.wait.runId);
    const run = agentId => execute({agentId, input:'test'});
    assert.equal((await run('bad-id')).success, false);
    const first = run('A');
    const second = await run('B');
    gate.resolve();
    const a = await first;
    const retry = await run('B');
    assert.equal(a === 'A', failure === 'none');
    assert.equal(second, index ? 'busy' : 'B');
    assert.equal(retry, index && failure !== 'none' ? 'B' : 'busy');
    assert.deepEqual(calls, index && failure === 'none' ? ['A'] : ['A','B']);
    assert.equal(jobs.length, failure === 'before-enqueue' || (index && failure === 'none') ? 1 : 2);
    console.log(index ? 'proposed' : 'original', failure, {calls, jobs, second, retry});
  }
}
