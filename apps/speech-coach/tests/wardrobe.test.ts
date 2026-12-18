import { test } from "node:test";
import assert from "node:assert/strict";
import { OUTFITS } from "../src/lib/mascotKeys.ts";
import { forAudience, forHome, wardrobeFor, WARDROBE, type Occasion } from "../src/lib/wardrobe.ts";
import { practiceDays, stageFor, STAGES } from "../src/lib/habit.ts";
import { PERSONAS } from "../src/data/personas.ts";
import { motion, type Signal } from "../src/mascot/motion.ts";
import { stillExpression } from "../src/mascot/director.ts";
import { EMOTIONS, type SessionRecord } from "../src/lib/types.ts";
import { readFileSync } from "node:fs";

const input: Signal = { outfit:"labcoat", emotion:"idle", level:0, talking:false, intensity:1, entryFront:true };

test("자동 의상 — 다섯 관계 단계와 일곱 상황을 빠짐없이 배정한다", () => {
  const expected = [
    ["labcoat", "labcoat", "labcoat", "jacket", "labcoat", "labcoat", "labcoat"],
    ["labcoat", "cardigan", "labcoat", "jacket", "blouse", "cardigan", "blouse"],
    ["blouse", "cardigan", "labcoat", "jacket", "blouse", "cardigan", "blouse"],
    ["blouse", "cardigan", "jacket", "jacket", "blouse", "cardigan", "cardigan"],
    ["cardigan", "bolero", "jacket", "jacket", "blouse", "cardigan", "cardigan"],
  ];
  const keys: Occasion[] = ["home", "homeDone", "advisor", "reviewer", "outsider", "junior", "report"];
  assert.deepEqual(Object.keys(WARDROBE).sort(), keys.slice().sort());
  for (const {min,level} of STAGES) {
    assert.equal(stageFor(min).level, level);
    if (min) assert.equal(stageFor(min-1).level, level-1);
    assert.deepEqual(keys.map(k => wardrobeFor(level,k)),expected[level-1]);
    for (const p of PERSONAS) assert.equal(forAudience(p.id), p.id);
  }
  assert.equal(forAudience("toString"),"advisor");
  assert.equal(forHome(NaN,false),"labcoat");
  assert.equal(forHome(8,true),"labcoat");
});

test("홈은 기존 연습일 판정만 따른다. 119초, 전날 연습으로 오늘의 옷을 바꾸지 않는다",()=>{
  const today="2026-03-11";
  const done=(seconds:number,date=today) => practiceDays([{date,summary:{durationSec:seconds}} as SessionRecord]).has(today);
  assert.equal(forHome(5,done(119)), "cardigan");
  assert.equal(forHome(5,done(120,"2026-03-10")), "cardigan");
  assert.equal(forHome(5,done(120)), "bolero");
});

test("의상과 빠른 재선택이 표정·시선·입·호흡·머리 관성의 시계를 바꾸지 않는다",()=>{
 for(const outfit of OUTFITS){
   const a=motion(input,()=>.351), b=motion({...input,outfit},()=>.351);
   for(let i=0;i<540;i++){
     const e={...input, emotion:EMOTIONS[Math.floor(i/36)],level:(i%27)/28,talking:i%71<38, presenting:i>447};
     const visible=i<55?outfit:OUTFITS[Math.floor(i/17)%5];
     const dt=i===0?0:i%72===57?.094:1/60;
     const orig=a(e,dt), switched=b({...e,outfit:visible},dt);
     assert.deepEqual(switched.pose,orig.pose);
     assert.deepEqual(switched.dynamics,orig.dynamics);
     if(e.presenting) assert.equal(switched.pose.mouth,0);
     assert.ok(switched.weights.every(v => v>=0 && v<=1));
     assert.ok(Math.abs(switched.weights.reduce((sum,v)=>v+sum,0)-1)<1e-8);
   }
 }
});

test("모든 20개 방향에서 준비 후 420ms 안에 목표 옷으로 정착하고 피부는 하나만 남는다",()=>{
 for(const a of OUTFITS)for(const b of OUTFITS)if(a!==b){
  const tick=motion({...input,outfit:a},()=>.12);
  tick({...input,outfit:a},0);
  const look={...input,outfit:b};
  for(let i=0;i<21;i++){
   const {weights}=tick(look,.02);
   assert.ok(weights.every((w,j)=> w===0||[a,b].includes(OUTFITS[j])));
   if(i===10)assert.ok(weights[OUTFITS.indexOf(b)]>.48&&weights[OUTFITS.indexOf(b)]<.6);
   if(i===20)assert.equal(weights[OUTFITS.indexOf(b)],1);
  }
 }
});

test("움직임 줄이기는 같은 표정에서 같은 고개와 호흡 값을 준다",()=>{
 for(const e of EMOTIONS){
  const frame=stillExpression(e);
  assert.equal(frame.x,0);assert.equal(frame.y,0);
  assert.deepEqual(stillExpression(e),frame);
 }
});

test("새 옷의 양쪽 해상도와 비어 있지 않은 재질 시트가 정적 자산으로 존재한다",()=>{
 for(const k of [...OUTFITS,"locks"]){
  const pairs:[string,number,number][]=k==="locks"?[["",1024,1056]]:k==="labcoat"?[]:[["",1024,640],["-384",384,384],["-576",576,576]];
  for(const [suffix,width,height]of pairs){
   const data=readFileSync(new URL("../src/mascot/rig/registered/"+k+suffix+".png",import.meta.url));
   assert.equal(data.readUInt32BE(16),width);assert.equal(data.readUInt32BE(20),height);
   assert.equal(data.readUInt8(25),6);
  }
 }
});

