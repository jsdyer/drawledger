import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {sample, compareRounds} from '../web/replay-model.mjs';
const records = JSON.parse(readFileSync(new URL('../web/data/rounds.json',import.meta.url))).map(
  r => ({...r, round:r.number, group:r.group.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')})
);

test('a fixed example replays four cut-offs and only the exact version', () => {
  const measured=compareRounds(records, sample);
  assert.deepEqual(measured.rows.map(r=>[r.round,r.gap]),[['460',-14],['455',9],['452',3],['450',-25]]);
  assert.deepEqual(measured.count,{above:2,tied:0,below:2});
  const changed=compareRounds(records, {...sample, score:'407'});
  assert.equal(changed.count.tied,1);
  assert.equal(changed.rows[2].tie,'July 13, 2026 at 19:22:00 UTC');
  assert.match(changed.rows[2].source,/q=452$/);
});
test('coverage grows, ties can lack dates and zero differences have zero range', () => {
  const future={group:'example-v3',round:'901a',date:'2028-01-01',score:'410',tie:''};
  const one=compareRounds([future,...records],{...sample,period:'8',group:'example-v3'});
  assert.equal(one.rows.length,1);
  assert.equal(one.max,0);
  assert.equal(one.rows[0].tie,'');
  assert.equal(compareRounds(records,{...sample,period:'4'}).rows.length,4);
  assert.ok(compareRounds(records,{...sample,period:'all'}).rows.length>4);
});
test('invalid numbers, reversed dates and absent records cannot leave a result', () => {
  for (const score of ['','40.5','1e2','1201','-1']) assert.ok(compareRounds(records,{...sample,score}).error);
  for (const score of ['0','1200']) assert.ok(compareRounds(records,{...sample,score}).rows);
  assert.ok(compareRounds(records,{...sample,start:'2030-01-01'}).error);
  assert.ok(compareRounds(records,{...sample,group:'unknown'}).error);
});
