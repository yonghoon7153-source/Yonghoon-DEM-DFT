import test from 'node:test';
import assert from 'node:assert/strict';
import { EMOTIONS } from '../src/lib/types.ts';
import { OUTFITS } from '../src/lib/mascotKeys.ts';
import { reviewerCue } from '../src/lib/relationship.ts';
import { load } from '../src/lib/store.ts';
import { gateEmotion, say } from '../src/lib/dialogue.ts';
import { stillExpression } from '../src/mascot/director.ts';
import { motion } from '../src/mascot/motion.ts';
import { EMO } from '../server/speech.mjs';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

test('reviewer shifts from appraisal to question and reasoning without changing speech consent',()=>{
 const data=load();
 for(let i=1;i<=5;i++){
  assert.equal(reviewerCue(data,i).emotion,'professor');
  assert.equal(reviewerCue(data,i,'question').emotion,'question');
  assert.equal(reviewerCue(data,i,'conclusion').emotion,'thinking');
  assert.match(reviewerCue(data,i).text,/주세요/);
 }
});
test('all expressions have distinct face controls even without head turns',()=>{
 const poses=EMOTIONS.map(e=>{
   const p=stillExpression(e);
   return [p.eyeL,p.eyeR,p.eyeX,p.eyeY,p.browL,p.browR,p.form,p.mouth,p.smile,p.sad,p.blush,p.pout].join(',');
 });
 assert.equal(new Set(poses).size,16);
});
test('pride is gated and all facial cues have a valid voice mapping',()=>{
 assert.equal(gateEmotion('proud',1),'nod');
 assert.equal(gateEmotion('proud',2),'praise');
 for(const stage of [3,4,5])assert.equal(gateEmotion('proud',stage),'proud');
 for(const e of EMOTIONS)assert.ok(Object.hasOwn(EMO,e));
});
test('praise changes at the corresponding speech line, not on a second timer',()=>{
 const u=say('praise_met',{stage:3,name:'',vars:{title:'속도',value:'300',unit:'음절'}})!;
 assert.ok(u);assert.equal(u.faces?.[1],'proud');assert.deepEqual(u.faces,u.lines.map(x=>x.emotion));
});
test('live expressions cannot open the coach mouth in response to the presenter',()=>{
 for(const emotion of EMOTIONS){
  const s={emotion,outfit:'jacket' as const,talking:true,presenting:true,listenLevel:1,level:1,intensity:1};
  const step=motion(s);
  for(let i=0;i<30;i++)assert.equal(step(s,1/30).pose.mouth,0);
 }
});
test('each wardrobe has 16 unique registered poses on non-WebGL devices',()=>{
 for(const o of OUTFITS){
  const ids=EMOTIONS.map(e=>{
   const name=e==='idle'?'registered/'+(o==='labcoat'?'entry':o)+'-384.png':'rests/'+o+'-'+e+'.webp';
   return createHash('sha256').update(readFileSync(new URL('../src/mascot/rig/'+name,import.meta.url))).digest('hex');
  });
  assert.equal(new Set(ids).size,16);
 }
});
