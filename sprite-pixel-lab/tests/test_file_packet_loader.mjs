import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
const folder='sprite-pixel-lab/research/experiments/R009/attempts/PIXEL-R009-B-REPEAT-01/';
const bytes=fs.readFileSync(folder+'tool-packet.json');
const good={job_id:'PIXEL-R009-B-REPEAT-01',packet_sha256:crypto.createHash('sha256').update(bytes).digest('hex'),packet:JSON.parse(bytes)};
const wrapper=fs.readFileSync(folder+'function-call-v2.js','utf8');
const AsyncFunction=Object.getPrototypeOf(async()=>{}).constructor;
for(const [name,modify,expected] of [
  ['valid packet calls exactly once',v=>v,1],
  ['wrong job calls zero',v=>({...v,job_id:'wrong'}),0],
  ['wrong hash calls zero',v=>({...v,packet_sha256:'wrong'}),0],
  ['empty JSON calls zero',()=>({}),0],
  ['missing transparency calls zero',v=>({...v,packet:{...v.packet,transparent_background:false}}),0],
]) test(name,async()=>{
  let calls=0;const tools={exec_command:async()=>({exit_code:0,output:JSON.stringify(modify(good))}),image_gen__imagegen:async packet=>{calls++;assert.deepEqual(packet,good.packet);return {output_hint:'test artifact, no real image call'};}};
  const run=new AsyncFunction('tools','text',wrapper)(tools,()=>{});
  if(expected)await run;else await assert.rejects(run,/Wrong job/);
  assert.equal(calls,expected);
});
