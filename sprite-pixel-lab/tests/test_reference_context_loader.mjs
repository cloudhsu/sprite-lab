import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
const base='sprite-pixel-lab/research/experiments/R011/';
const jobs=JSON.parse(fs.readFileSync(base+'contract.json')).jobs;
const AsyncFunction=Object.getPrototypeOf(async()=>{}).constructor;
function fixture(job){const path=base+'attempts/'+job+'/',bytes=fs.readFileSync(path+'tool-packet.json');return {wrapper:fs.readFileSync(path+'function-call-v2.js','utf8'),good:{job_id:job,packet_sha256:crypto.createHash('sha256').update(bytes).digest('hex'),packet:JSON.parse(bytes)}};}
for(const job of jobs)test(job+' uses exact file packet once',async()=>{
  const {wrapper,good}=fixture(job);let count=0;
  await new AsyncFunction('tools','text',wrapper)({exec_command:async()=>({exit_code:0,output:JSON.stringify(good)}),image_gen__imagegen:async packet=>{count++;assert.deepEqual(packet,good.packet);return {output_hint:'mock only'};}},()=>{});
  assert.equal(count,1);
});
for(const [label,change]of [['wrong job',v=>({...v,job_id:'wrong'})],['wrong hash',v=>({...v,packet_sha256:'wrong'})],['empty JSON',()=>({})]])test(label+' refuses before model call',async()=>{
  const {wrapper,good}=fixture(jobs[0]);let count=0;
  await assert.rejects(new AsyncFunction('tools','text',wrapper)({exec_command:async()=>({exit_code:0,output:JSON.stringify(change(good))}),image_gen__imagegen:async()=>{count++;return {}; }},()=>{}),/Wrong job/);
  assert.equal(count,0);
});
