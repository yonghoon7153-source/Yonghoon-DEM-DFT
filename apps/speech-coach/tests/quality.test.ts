import {test} from "node:test";
import assert from "node:assert/strict";
import {coach,COACHING} from "../src/data/coaching.ts";
import {BUILTIN_TALKS,GENERAL,generalQuestions,LEVELS} from "../src/data/talks.ts";
import {CRITIQUES,TIPS} from "../src/data/kb.ts";
import {MISSIONS,COMEBACK_MISSION} from "../src/lib/habit.ts";
import {PERSONAS} from "../src/data/personas.ts";
const ok={t:30,rmsDb:-30,speaking:true,level:.5,pace20s:300,fillersLastMin:2,facing:true,facePresent:true,silenceSec:0,interim:"",sttOk:true};
const cases={
 pause:{speaking:false,silenceSec:7}, fast:{pace20s:361}, filler:{fillersLastMin:6},
 keyword:{t:110},close:{t:160}, good:{}
};
for(const [kind,patch] of Object.entries(cases))test('코칭 조건과 연결된 자막 '+kind,()=>{
 const cue=coach()({...ok,...patch},180,260,340,true,"사례");
 assert.equal(cue?.kind,kind);
 assert.ok(cue?.text.includes(kind==="keyword"?"사례":COACHING[cue.kind].text));
});
test("무측정 모드에선 마무리만",()=>{
 const run=coach();
 assert.equal(run(ok,180,260,340,false),null);
 assert.equal(run({...ok,t:165},180,260,340,false)?.kind,"close");
 assert.equal(run({...ok,t:206},180,260,340,false),null);
});
test("받아쓰기 실패와 빈 핵심어를 놓친 말로 판단하지 않음",()=>{
 for(const [sttOk,k] of [[false,"가"],[true,undefined]] as const)
 assert.equal(coach()({...ok,t:110,sttOk,pace20s:null,fillersLastMin:null},180,260,340,true,k),null);
});
test("30초 간격과 같은 종류 75초, 종료 전 여백",()=>{
 const run=coach(), cue=(t:number,pace20s=300)=>run({...ok,t,pace20s},180,260,340,true)?.kind;
 assert.deepEqual([cue(10),cue(30),cue(59,400),cue(60,400),cue(90),cue(105),cue(135,400),cue(160)],
 [undefined,"good",undefined,"fast",undefined,"good",undefined,"close"]);
});
test("팁과 미션, 4종 청중, 코칭에서 끊어진 연결 없음",()=>{
 const ids=new Set(CRITIQUES.map(c=>c.id));
 for(const id of [...TIPS.flatMap(t=>t.links),...[...MISSIONS,COMEBACK_MISSION].map(m=>m.critique),...Object.values(COACHING).map(c=>c.tip),...PERSONAS.flatMap(p=>generalQuestions(p.id)).flatMap(q=>q.links)])assert.ok(ids.has(id),id);
 assert.equal(Object.keys(GENERAL).length,4);
 assert.equal(new Set(PERSONAS.flatMap(p=>generalQuestions(p.id)).map(x=>x.id)).size,48);
});
test("기본 콘텐츠에 개인 주제나 경로를 노출하지 않음",()=>{
 assert.ok(!/2026-08|kb\/|DEM·DFT/.test(JSON.stringify([GENERAL,BUILTIN_TALKS])));
 assert.ok(BUILTIN_TALKS.every(t=>!t.keywords.length));
 assert.ok(LEVELS[0].gap>LEVELS[1].gap&&LEVELS[1].gap>LEVELS[2].gap);
});

import {burstDetector,restAttention,posture} from "../src/mascot/posture.ts";
import {stillExpression} from "../src/mascot/director.ts";
test("2.4초에 9번 미만이거나 간격이 길면 삐치지 않는다",()=>{
 const rapid=burstDetector(),slow=burstDetector();
 for(let i=0;i<25;i++){
   assert.equal(rapid(i*210),i>=8);
   assert.equal(slow(i*400),false);
 }
 assert.equal(rapid(10000),false);
});
test("웃음 상한과 삐짐 상한, 어깨 연동과 5초 안의 점진적 복귀",()=>{
 const move=posture(),burst=burstDetector();
 const touch={...restAttention(),streak:0,burst:false};
 const frame=(i:number)=>{
   const p=stillExpression("idle");
   if(i<240&&i%12===0){
     touch.taps++;touch.streak++;touch.burst=burst(i*1000/60);
   }
   move(p,touch,i/60,1/60,1,0,true);
   assert.ok(p.smile<=.861 && p.blush<=.451 && p.mouth<.05);
   assert.ok((p.cheekPuff??0)<=1);
   return p;
 };
 const seq=Array.from({length:540},(_,i)=>frame(i));
 assert.ok(seq[70].smile>.7&&seq[70].torso![1]<0);
 assert.equal(seq[200].cheekPuff,1);
 assert.ok(seq[380].cheekPuff!>0&&seq[380].cheekPuff!<1);
 assert.equal(seq[539].cheekPuff??0,0);
 assert.equal(seq[539].form,stillExpression("idle").form);
});
import {reliable} from "../src/lib/sense.ts";
test("받아쓰기 신뢰도 경계와 누락",()=>{
 for(const v of [undefined,null,0,.49,NaN,1.2,"1"])assert.equal(reliable(v),false);
 for(const v of [.5,.9,1])assert.equal(reliable(v),true);
});
test("청중마다 서로 다른 질문 12개 이상",()=>{
 for(const id of Object.keys(GENERAL))assert.ok(new Set(generalQuestions(id).map(q=>q.text)).size>=12);
});
