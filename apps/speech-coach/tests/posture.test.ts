import { test } from "node:test";
import assert from "node:assert/strict";
import { motion, type Signal } from "../src/mascot/motion.ts";
import { burstDetector, restAttention } from "../src/mascot/posture.ts";
import { OUTFITS } from "../src/lib/mascotKeys.ts";

const idle:Signal={outfit:"labcoat",emotion:"idle",entryFront:true,intensity:1,talking:false,level:0,afterLine:true};
test("touch leads with gaze, springs home, never restores a smile",()=>{
 for(const dir of [-1,1]){
  const attention=restAttention(),s={...idle,attention},step=motion(s,()=>.7);
  for(let i=0;i<80;i++)step(s,1/60);
  Object.assign(attention,{x:dir,y:-.85,held:true});
  const early=step(s,1/30).pose;
  assert.ok(early.eyeX*dir>.3 && early.eyeY>.2);
  for(let i=0;i<40;i++)step(s,1/60);
  const p=step(s,1/60).pose;
  assert.ok(p.z*dir>5 && p.torso![0]*dir>21);
  attention.held=false;
  for(let i=0;i<90;i++)step(s,1/60);
  const q=step(s,1/60).pose;
  assert.ok(Math.abs(q.torso![0])<12 && Math.abs(q.z)<2);
  assert.deepEqual([q.smile,q.mouth,q.form],[0,0,.2]);
 }
});
test("short tap between frames and speech leave mouth timing independent across five garments",()=>{
 for(const outfit of OUTFITS){
  const attention=restAttention();
  const a=motion(idle,()=>.35),b=motion(idle,()=>.35);
  for(let i=0;i<120;i++){
   if(i===15)Object.assign(attention,{x:-.95,taps:1});
   const s={...idle,outfit,emotion:"praise" as const,afterLine:false,talking:true,voiceDriven:true,level:(i%8)/8};
   const v=a({...s,attention},1/60), ref=b(s,1/60);
   assert.equal(v.pose.mouth,ref.pose.mouth);
   assert.deepEqual(v.weights,ref.weights);
   if(i===23)assert.ok(v.pose.z<ref.pose.z-1);
   assert.ok(v.pose.torso!.every(n=>Math.abs(n)<45));
  }
 }
});
test("smile onset lifts shoulders once, idle and presentation stay quiet",()=>{
 const s={...idle,attention:restAttention()};
 const a=motion(s,()=>.7),b=motion(s,()=>.7);
 let lift=0;
 for(let i=0;i<320;i++){
  const p=a(i<65?{...s,emotion:"cheer",afterLine:false}:s,1/60).pose;
  const q=b(s,1/60).pose;
  lift=Math.max(lift,q.torso![1]-p.torso![1]);
  if(i>240)assert.ok(Math.abs(p.torso![1]-q.torso![1])<.5);
 }
 assert.ok(lift>3);
 const p=a({...s,presenting:true,level:1,listenLevel:1,talking:true},.1).pose;
 assert.equal(p.mouth,0);
});

test("an idle turn yields to a left drag and resumes without altering the voice",()=>{
 const attention=restAttention(),s={...idle,attention,entryFront:false};
 const step=motion(s,()=>.5);
 for(let i=0;i<45;i++)step(s,1/60);
 assert.ok(step(s,1/60).pose.x>8);
 Object.assign(attention,{held:true,x:-.9});
 for(let i=0;i<36;i++)step(s,1/60);
 const p=step(s,1/60).pose;
 assert.ok(p.x<.25 && p.eyeX<-.5 && p.z<-5);
 assert.equal(p.mouth,0);
});

test("tap and drag hold a gentle smile, then eyes, lips and shoulders ease fully home",()=>{
 for(const held of [false,true]){
  const attention=restAttention(),s={...idle,attention};
  const control={...idle,attention:restAttention()};
  const step=motion(s,()=>.7),base=motion(control,()=>.7);
  function frame(){
   const p=step(s,1/60).pose,ref=base(control,1/60).pose;
   return {p,ref,lift:ref.torso![1]-p.torso![1]};
  }
  for(let i=0;i<80;i++)frame();
  Object.assign(attention,{held,dragging:held,taps:held?0:1,x:.6});
  for(let i=0;i<(held?150:15);i++)frame();
  attention.held=false;
  const top=frame();
  assert.ok(top.p.smile>.7 && top.p.form>.5 && top.lift>6);
  assert.ok(top.p.eyeL<top.ref.eyeL && top.p.eyeR<top.ref.eyeR);
  let prev=top.p.smile;
  for(let i=1;i<=180;i++){
   const {p,ref,lift}=frame();
   if(i<28)assert.equal(p.smile,top.p.smile);
   if(i===60)assert.ok(p.smile>.25 && p.smile<.55);
   assert.ok(p.smile<=prev && prev-p.smile<.03);
   assert.ok(Math.abs(lift/top.lift-p.smile/top.p.smile)<.001);
   if(i>=90)assert.deepEqual([p.smile,p.form,p.eyeL,p.eyeR,lift],[0,.2,ref.eyeL,ref.eyeR,0]);
   prev=p.smile;
  }
 }
});

test("touch location, streak and sustained contact vary the smile without opening the jaw",()=>{
 function sample(y:number,streak=1,held=false,dragging=false){
  const attention={...restAttention(),x:.22,y,taps:held?0:1,held,dragging,streak};
  const s={...idle,attention}, step=motion(s,()=>.7);
  for(let i=0;i<(held?85:30);i++)step(s,1/60);
  const p=step(s,1/60).pose;
  assert.equal(p.mouth,0);
  attention.held=false;
  for(let i=0;i<145;i++)step(s,1/60);
  const rest=step(s,1/60).pose;
  assert.deepEqual([rest.mouth,rest.form,rest.smile,rest.blush],[0,.2,0,0]);
  return p;
 }
 const single=sample(0),twice=sample(0,2),triple=sample(0,3);
 assert.ok(single.eyeL>twice.eyeL && twice.eyeL>triple.eyeL);
 assert.ok(single.blush<twice.blush && twice.blush<triple.blush);
 const head=sample(-.3),body=sample(.5);
 assert.ok(head.blush>body.blush && head.form<body.form);
 const hold=sample(0,1,true),drag=sample(0,1,true,true);
 assert.ok(hold.z>drag.z && hold.eyeL<drag.eyeL);
});

test("rapid taps plateau without closing eyes, opening the jaw or stacking shoulder lifts",()=>{
 for(const y of [-.45,0,.5]){
  const attention={...restAttention(),y,streak:0};
  const s={...idle,attention},control={...idle,attention:{...restAttention(),y,held:true,dragging:true}};
  const step=motion(s,()=>.7),base=motion(control,()=>.7);
  const peaks:number[]=[];
  const restSignal={...idle,attention:restAttention()},plain=motion(restSignal,()=>.7);
  for(let i=0;i<240;i++){
   attention.held=i%12<3;
   if(i%12===3){attention.taps++;attention.streak++;}
   const p=step(s,1/60).pose,q=base(control,1/60).pose;
   if(y===0)assert.ok(plain(restSignal,1/60).pose.torso![1]-p.torso![1]<=13.001);
   assert.ok(p.smile<=.86001 && p.form<=.69001 && p.blush<=.45001);
   assert.equal(p.mouth,0);
   // The drag reference applies a 24% lid reduction to the same blink.
   for(const eye of ["eyeL","eyeR"] as const)assert.ok(p[eye]+1e-6>=q[eye]*.6/.76);
   if(i%12===11)peaks.push(p.smile);
  }
  assert.ok(peaks[1]>peaks[0] && peaks[2]>peaks[1]);
  assert.ok(peaks[2]-peaks[1]<peaks[1]-peaks[0]);
  assert.ok(Math.abs(peaks[6]-peaks[19])<.0001);
  for(let i=0;i<150;i++)step(s,1/60);
  const rest=step(s,1/60).pose;
  assert.deepEqual([rest.mouth,rest.form,rest.smile,rest.blush],[0,.2,0,0]);
 }
});

test("only nine completed taps in a rolling 2.4 seconds trigger the pout",()=>{
 const fast=burstDetector(),slow=burstDetector();
 for(let i=0;i<40;i++){
  assert.equal(fast(i*300),i>=8);
  assert.equal(slow(i*301),false);
 }
 assert.equal(fast(15000),false);
});

test("extra taps sustain one bounded pout, then release to the resting smile",()=>{
 const attention=restAttention(),s={...idle,attention},step=motion(s,()=>.7);
 const burst=burstDetector();
 for(let i=0;i<360;i++){
  if(i%12===0){attention.taps++;attention.burst=burst(i*1000/60);}
  const p=step(s,1/60).pose;
  if(i<96)assert.equal(p.cheekPuff,undefined);
  if(i>130){
   assert.equal(p.cheekPuff,1);
   assert.ok(Math.abs(p.pout-.55)<1e-6 && Math.abs(p.form+.32)<1e-6);
   assert.equal(p.mouth,0);
   assert.ok(Math.abs(p.z)<7);
  }
 }
 let prev=1;
 for(let i=0;i<400;i++){
  const p=step(s,1/60).pose, puff=p.cheekPuff??0;
  assert.ok(prev>=puff && prev-puff<.01);
  if(i===150)assert.ok(puff>.15 && puff<.6);
  if(i>265)assert.deepEqual([puff,p.pout,p.form,p.smile],[0,0,.2,0]);
  prev=puff;
 }
});

test("pouting doesn't override speech articulation",()=>{
 const s={...idle,talking:true,voiceDriven:true,attention:{...restAttention(),burst:true,taps:9}};
 const step=motion(s,()=>.7),ref=motion(idle,()=>.7);
 for(let i=0;i<180;i++){
  const signal={...s,level:(i%9)/9,round:.6};
  const p=step(signal,1/60).pose,q=ref({...signal,attention:undefined},1/60).pose;
  assert.deepEqual([p.mouth,p.round,p.pout],[q.mouth,q.round,q.pout]);
 }
});
