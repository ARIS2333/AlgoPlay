import test from 'node:test';
import assert from 'node:assert/strict';
import {makeDraft,parseDraft} from './inputs.js';

test('linked list can be typed without JSON syntax',()=>{
 assert.deepEqual(parseDraft({values:[3,8,2,6]},{values:'5, 2, -1'}),{values:[5,2,-1]});
 assert.deepEqual(parseDraft({values:[3]},{values:''}),{values:[]});
});
test('numeric fields reject missing, fractional and incomplete values',()=>{
 for(const n of ['','1e','2.5','Infinity'])assert.throws(()=>parseDraft({n:4},{n}));
 assert.deepEqual(parseDraft({n:4},{n:'12'}),{n:12});
});
test('tree preserves absent nodes',()=>{
 assert.deepEqual(parseDraft({tree:[1,null,3]},{tree:'8, null, 10'}),{tree:[8,null,10]});
});
test('edge list uses one pair per line and validates each pair',()=>{
 assert.deepEqual(parseDraft({edges:[[0,1]]},{edges:'0, 2\n2, 3'}),{edges:[[0,2],[2,3]]});
 assert.throws(()=>parseDraft({edges:[[0,1]]},{edges:'0, 2, 3'}),/2 values/);
 assert.deepEqual(parseDraft({edges:[]},{edges:'0, 1'}),{edges:[[0,1]]});
});
test('text fields preserve bracket characters and spaces exactly',()=>{
 assert.deepEqual(parseDraft({text:'()'},{text:'{[()]}'}),{text:'{[()]}'});
 const sample={graph:{A:['B','C'],B:[],C:[]},start:'A'};
 assert.deepEqual(parseDraft(sample,makeDraft(sample)),sample);
});
test('string lists can contain quoted commas',()=>{
 assert.deepEqual(parseDraft({words:['hello']},{words:'"hello, world", next'}),{words:['hello, world','next']});
});
test('matrix and mixed numeric lists retain floats',()=>{
 const sample={grid:[[1,2.5],[3,4]],values:[1,2.5]};
 assert.deepEqual(parseDraft(sample,makeDraft(sample)),sample);
});

test('weighted edges and null children under root remain editable',()=>{
 assert.deepEqual(parseDraft({edges:[[0,1,5]]},{edges:'1, 2, 7'}),{edges:[[1,2,7]]});
 assert.deepEqual(parseDraft({root:[1,2,3]},{root:'8, 3, 10, null, 6, 9, 14'}),{root:[8,3,10,null,6,9,14]});
});
