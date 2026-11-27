import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

// Execute the actual scheduler prefix. DOM rendering and network code are
// intentionally excluded here and are exercised by the actual browser check.
const source=fs.readFileSync(new URL('../sprite-layer-lab/viewer/app.js',import.meta.url),'utf8');
const prefix=source.slice(0,source.indexOf('function writeLocation'));
assert(prefix.includes('function schedule()'));

function scheduler({mode,speed=1}={}){
 let now=0,nextId=1;const pending=new Map();
 const nodes={speed:{value:String(speed)},play:{textContent:'暫停'}};
 const context=vm.createContext({document:{getElementById:id=>nodes[id]},window:{Pose3DViewer:class{}},
  performance:{now:()=>now},setTimeout:(callback,delay)=>{const id=nextId++;pending.set(id,{at:now+delay,callback});return id;},
  clearTimeout:id=>pending.delete(id),observed:[]});
 vm.runInContext(prefix,context);
 const direction={playback_mode:mode,frames:[{id:'F02',duration_ms:90},{id:'F03',duration_ms:140},{id:'F04',duration_ms:65}]};
 context.fixture=direction;
 vm.runInContext("state.catalog={versions:[{id:'test',directions:{SE:fixture}}]};state.version='test';state.direction='SE';state.playing=true;function selectFrame(index){state.frame=index;observed.push({index,at:performance.now()});} selectFrame(0);schedule();",context);
 return {advanceTo(target){let steps=0;while(true){const ready=[...pending].filter(([,v])=>v.at<=target).sort((a,b)=>a[1].at-b[1].at)[0];if(!ready)break;assert(++steps<1000);pending.delete(ready[0]);now=ready[1].at;ready[1].callback();}now=target;},
  events:()=>JSON.parse(JSON.stringify(context.observed)),state:()=>JSON.parse(vm.runInContext('JSON.stringify({frame:state.frame,playing:state.playing,nextFrameAt:state.nextFrameAt})',context)),
  stop:()=>vm.runInContext('stop()',context),pending:()=>pending.size,label:()=>nodes.play.textContent};
}

test('once preserves 90/140/65 exposures and holds the final frame',()=>{
 const s=scheduler({mode:'once'});s.advanceTo(294);
 assert.deepEqual(s.events(),[{index:0,at:0},{index:1,at:90},{index:2,at:230}]);assert.equal(s.state().playing,true);
 s.advanceTo(295);assert.deepEqual(s.state(),{frame:2,playing:false,nextFrameAt:null});assert.equal(s.pending(),0);assert.equal(s.label(),'播放');
 s.advanceTo(1000);assert.equal(s.events().length,3);
});

test('missing mode keeps existing cyclic playback',()=>{
 const s=scheduler();s.advanceTo(385);
 assert.deepEqual(s.events(),[{index:0,at:0},{index:1,at:90},{index:2,at:230},{index:0,at:295},{index:1,at:385}]);
 assert.equal(s.state().playing,true);
});

test('once obeys selected 2x speed without wrapping',()=>{
 const s=scheduler({mode:'once',speed:2});s.advanceTo(147.5);
 assert.deepEqual(s.events(),[{index:0,at:0},{index:1,at:45},{index:2,at:115}]);assert.equal(s.state().frame,2);assert.equal(s.state().playing,false);
});

test('stopping cancels the scheduled exposure transition',()=>{
 const s=scheduler({mode:'once'});s.advanceTo(30);s.stop();s.advanceTo(500);
 assert.deepEqual(s.events(),[{index:0,at:0}]);assert.equal(s.pending(),0);assert.equal(s.state().playing,false);
});
