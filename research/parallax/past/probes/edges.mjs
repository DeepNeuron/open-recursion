import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { stripTypeScriptTypes } from 'node:module';
import assert from 'node:assert/strict';

function extract(file, oid, start, end) {
  const src = readFileSync(join(process.argv[2],file), 'utf8');
  assert.equal(createHash('sha1').update('blob '+Buffer.byteLength(src)+'\0'+src).digest('hex'), oid);
  const a = src.indexOf(start), b = src.indexOf(end, a);
  assert(a >= 0 && b > a);
  return src.slice(a,b);
}
const code = extract('dictionary-input.tsx', '6ac92c2adde66d380a08abd747852a618973fda5',
                     'function toRecord(', 'export type DictionaryInputProps');
const toRecord = Function(stripTypeScriptTypes(code)+'\nreturn toRecord')();
const item = value => ({key:'X-Two', value});
assert.deepEqual(toRecord([item('b'),item('z')]), toRecord([item('z')]));
assert.notDeepEqual(toRecord([item('z'), item('b')]), toRecord([item('z')]));
console.log('duplicate row equals single last value');

const helper = extract('World.js','896744e8ebae71950c2d31be484823889b75d0c5',
                       'var HasRoundingOverlap =', '/**');
const test = Function('MATH_CONST', helper+'\nreturn HasRoundingOverlap')({EPSILON:1e-6});
let checks = 0;
for (const horizontal of [true,false]) {
  for (const sign of [1,-1]) {
    for (const d of [1e-12, 1e-6, 1.01e-6, 0.1]) {
      const a = {overlapX:sign, overlapY:sign, left:0, top:0, right:d, bottom:d};
      const b = {...a};
      assert.equal(test(a,b,horizontal), d <= 1e-6);
      assert.equal(test({...a,isCircle:true},b,horizontal), false);
      assert.equal(test(a,{...b,customSeparateX:true,customSeparateY:true},horizontal), false);
      checks += 3;
    }
  }
}
console.log(checks, 'Phaser threshold and exclusion checks');
