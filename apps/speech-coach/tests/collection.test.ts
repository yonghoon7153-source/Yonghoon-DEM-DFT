import assert from "node:assert/strict";
import test from "node:test";
import {readFileSync} from "node:fs";
import {archive, collected, collectionContext, milestones, scriptTone} from "../src/lib/collection.ts";
import {load} from "../src/lib/store.ts";
import {validateEvent, isEligible, pickEvents, loadEvents, type EventContext, type EventScript} from "../src/lib/events.ts";
import {eventLines} from "../src/lib/eventSpeech.ts";
import {addDays, RULES, ymd} from "../src/lib/habit.ts";
import type {SessionRecord} from "../src/lib/types.ts";

const assets = (name:string) => JSON.parse(readFileSync(new URL("../public/events/"+name, import.meta.url),"utf8"));
const entries:EventScript[]=assets(assets("index.json").collection);
const someDay="2028-02-29";
const base:EventContext={
  now:new Date(someDay+"T09:00:00"), point:"home", stage:5, temperature:"warm",unlocked:[],
  seen:{},daysAway:30,newStageReached:null,streak:63,affinity:750,practiceDays:100,sinceFirstPractice:30,
  milestones:{first_session:1,first_full_talk:1,mission_met_count:70,qa_answers:100},
  collectionOpen:true,
};

test("새 추억이 모두 유효하고 조건을 만족할 수 있다. 비활성·이미 저장·이미 열었을 때는 재발견하지 않는다",()=>{
  assert.ok(entries.length>=20);
  assert.equal(new Set(entries.map(e=>e.id)).size, entries.length);
  const kinds=new Set(entries.map(e=>e.trigger.type));
  assert.ok(kinds.size>=9);
  for(const [i,ev] of entries.entries()){
    assert.equal(validateEvent(ev).length,0);
    assert.ok(ev.keepsake && ev.film && ev.repeat?.mode==="once");
    assert.ok(!ev.rewards);
    let ctx:EventContext|undefined;
    search: for(let month=0;month<12;month++)for(let hour=0;hour<24;hour++)
      for(const sky of ["clear","clouds","rain","snow"] as const)for(const point of ["home","report"] as const){
        const c={...base,point,sky,now:new Date(2028,month,14,hour)};
        if (isEligible(ev,c)){ctx=c;break search;}
      }
    assert.ok(ctx,"열리지 않는 장면 "+i);
    assert.ok(!isEligible(ev,{...ctx,collectionOpen:false}));
    assert.ok(!isEligible(ev,{...ctx,reserved:[ev.id]}));
    assert.ok(!isEligible(ev,{...ctx,seen:{[ev.id]:someDay}}));
    assert.equal(pickEvents([ev],ctx).show,ev);
    for(const line of ev.lines)if(line.type==="choice")for(const opt of line.options){
      const n=ev.lines.findIndex(row=>row.label===opt.goto);
      assert.ok(n>0 && !opt.affinity && !opt.setFlag);
      assert.equal(eventLines(ev.lines,n,"").length,1);
    }
  }
});
test("새 추억은 조용히 보관하고 같은 날 중복 저장하거나 점수를 바꾸지 않는다",()=>{
  const d=load(), first=archive(d,entries[0],someDay);
  assert.equal(collected(d,entries).length,0);
  assert.equal(archive(first,entries[1],someDay), first);
  assert.equal(archive(first,entries[0],addDays(someDay,2)),first);
  assert.equal(first.habit,d.habit);
  const second=archive(first,entries[1],addDays(someDay,1));
  assert.deepEqual(collected(second,entries).map(r=>r.sealed),[true,true]);
  const opened={...second,seenEvents:{[entries[1].id]:someDay},eventQueue:first.eventQueue};
  assert.deepEqual(collected(opened,entries).map(r=>r.sealed),[true,false]);
  const off={...d,settings:{...d.settings,collectMoments:false}};
  assert.equal(archive(off,entries[1],someDay),off);
});
test("오늘 선택한 값은 자정을 넘기지 않는다. 미완료 연습은 새 기록으로 세지 않는다",()=>{
  const d=load(), now=base.now;
  d.settings.skyToday={date:ymd(now),value:"rain"};
  const row=(secs:number)=>({date:someDay,summary:{durationSec:secs},qa:[]}) as unknown as SessionRecord;
  d.sessions=[row(RULES.minPracticeSec-1)];
  assert.equal(milestones(d.sessions).first_session,0);
  assert.equal(collectionContext(d,now).collectionOpen,false);
  d.sessions.push(row(RULES.minPracticeSec));
  const c=collectionContext(d,now);
  assert.equal(c.collectionOpen,true);
  assert.equal(c.sky,"rain");
  assert.equal(c.sinceFirstPractice,0);
  const next=collectionContext(d,new Date("2028-03-01T00:00:01"));
  assert.equal(next.sky,undefined);
  assert.equal(next.sinceFirstPractice,1);
  assert.equal(collectionContext(archive(d,entries[0],someDay),now).collectionOpen,false);
});
test("반말은 동의와 단계가 모두 맞을 때만 적용하고 두 대답은 동시에 합성하지 않는다",()=>{
  for(const {lines} of entries){
    assert.deepEqual(scriptTone(lines,false,5),lines);
    assert.deepEqual(scriptTone(lines,true,3),lines);
    const familiar=scriptTone(lines,true,5);
    assert.ok(familiar.some((a,i)=>a!==lines[i]));
    const k=lines.findIndex(l=>l.type==="choice");
    assert.deepEqual(eventLines(familiar,k,""),[]);
    assert.ok(eventLines(familiar,1,"").length===k-1);
    for(let i=0;i<k;i++){
      const a=lines[i],b=familiar[i];
      if(a.type!=="choice"&&b.type!=="choice")assert.equal(b.text,a.casual??a.text);
    }
  }
});
test("한 묶음이 손상되어도 정상 대본은 남기고 오류에 내용이나 경로를 노출하지 않는다",async()=>{
  const original=globalThis.fetch;
  try{
    globalThis.fetch=async u=>{
      const f=String(u).split("/").pop()!;
      if(f==="index.json")return Response.json({files:["current.json","unknown.json"],collection:"album.json"});
      if(f==="unknown.json")return new Response(null,{status:404});
      return Response.json(f==="album.json"?[entries[1],entries[0],{...entries[2],film:{cover:"../example"}}]:entries[0]);
    };
    const r=await loadEvents();
    assert.equal(r.events.length,2);
    assert.equal(r.errors.length,3);
    assert.ok(!r.errors.join().includes(".json"));
  }finally{globalThis.fetch=original;}
});
