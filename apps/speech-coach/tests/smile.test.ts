import { test } from "node:test";
import assert from "node:assert/strict";
import { motion, type Signal } from "../src/mascot/motion.ts";
const base:Signal={outfit:"jacket", emotion:"professor", intensity:0, level:0, talking:false};
test("웃음은 유지한 뒤 직전 심사 표정으로 풀리고 같은 신호로 다시 시작하지 않는다",()=>{
 for (const emotion of ["praise","cheer","affectionate","proud","encourage","shy"] as const){
  const step=motion(base,()=>.9), original=step(base,0).pose;
  const seq=Array.from({length:200},()=>step({...base,emotion},1/60).pose);
  const peak=seq[35].smile;
  assert.ok(peak>original.smile);
  assert.equal(seq[65].smile,peak);
  assert.ok(seq[92].smile<peak && seq[92].smile>original.smile);
  for(const i of [119,199])for(const key of ["smile","form","blush","browL","mouth"] as const)
   assert.ok(Math.abs(seq[i][key]-original[key])<1e-6);
 }
});
test("짧은 웃음도 머무르며 새 질문이 오면 바로 이어진다",()=>{
 const step=motion(base,()=>.9);
 for(let i=0;i<12;i++)step({...base,emotion:"praise"},1/60);
 for(let i=0;i<36;i++)step(base,1/60);
 assert.ok(step(base,1/60).pose.smile>.95);
 for(let i=0;i<35;i++)step({...base,emotion:"question"},1/60);
 assert.ok(step({...base,emotion:"question"},1/60).pose.pout>.3);
});

import { dialogueEnded } from "../src/mascot/smile.ts";
test("voice completion and interruption release the face independently of caption index",()=>{
 const cue={visible:1,index:0,pending:false,speaking:false};
 assert.ok(dialogueEnded(cue,false,2));
 assert.ok(dialogueEnded({...cue,index:1,visible:2},false,2));
 assert.equal(dialogueEnded({...cue,pending:true},false,2),false);
 assert.equal(dialogueEnded({...cue,speaking:true},false,2),false);
 const text={...cue,visible:null};
 assert.equal(dialogueEnded(text,true,2),false);
 assert.ok(dialogueEnded({...text,index:1},false,2));
});
test("home nod, smile and replay settle to calm with only the painted resting smile",()=>{
 const idle={...base,emotion:'idle' as const,afterLine:true,entryFront:true,intensity:1};
 const step=motion(idle,()=>.55);
 for(const emotion of ['nod','praise','cheer','nod'] as const){
  for(let n=0;n<35;n++)step({...idle,afterLine:false,emotion},1/60);
  for(let n=0;n<900;n++){
   const p=step(idle,1/60).pose;
   if(n>30)assert.deepEqual([p.smile,p.form,p.mouth,p.blush],[0,.2,0,0]);
  }
 }
});

import { speechFrame } from "../src/mascot/speechFrame.ts";
test("cold start and GPU fallback follow actual syllables and close on silence or halt",()=>{
 const tiles=[0,.08,.35,.97,.2,0].map(current=>speechFrame({current}));
 assert.equal(tiles[0],0);
 assert.ok(tiles[1]>0 && tiles[2]>tiles[1] && tiles[3]>tiles[2] && tiles[4]<tiles[3]);
 assert.equal(tiles[5],0);
 assert.equal(speechFrame({current:1},true),0);
 assert.equal(speechFrame(),0);
 assert.notEqual(speechFrame({current:.5,round:1}),speechFrame({current:.5,round:0}));
});
test("replaying a coach line drives the mouth independently of smile release",()=>{
 const idle={...base,emotion:'idle' as const,afterLine:true,intensity:1,voiceDriven:true};
 const step=motion(idle,()=>.55);
 for (const emotion of ['professor','nod','praise'] as const){
   for (const level of [0,.1,.9,.2,0]) {
     let p;
     for(let i=0;i<20;i++)p=step({...idle,emotion,level,talking:level>0,afterLine:false},1/60).pose;
     if(level===0)assert.equal(p!.mouth,0);
     else assert.ok(p!.mouth>Math.sqrt(level)*.6);
   }
   for(let i=0;i<120;i++){
     const p=step(idle,1/60).pose;
     if(i>32)assert.deepEqual([p.smile,p.form,p.mouth],[0,.2,0]);
   }
 }
});
