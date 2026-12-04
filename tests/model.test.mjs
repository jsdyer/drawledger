import test from 'node:test';
import assert from 'node:assert/strict';
import {matchesRound} from '../web/model.mjs';
test('match literal round suffixes, category versions and years', () => {
  const row = {group:'french-v1', year:'2018', round:'91b'};
  assert.equal(matchesRound(row,{group:'french-v1',year:'2018',number:' #91B '}),true);
  for (const filters of [{group:'french-v2',year:'',number:''},{group:'',year:'2019',number:''},{group:'',year:'',number:'91'}]) {
    assert.equal(matchesRound(row,filters),false);
  }
});

import {summarize} from '../web/model.mjs';
test('draw summaries keep categories distinct and use the full filtered set',()=>{
  assert.equal(summarize([]),null);
  assert.deepEqual(summarize([{score:'505',invited:'99',group:'a'},{score:'400',invited:'1100',group:'b'}]),
    {low:400,high:505,largest:1100,invitations:1199,mixed:true});
});
