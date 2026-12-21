import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { BANMAL_EVENT, BIRTHDAY_EVENT, OPENING_BEATS, speechMode, speechOptions, changeSpeech, openingCue } from "../src/lib/relationship.ts";
import { load, mergeSettings } from "../src/lib/store.ts";
import { DIALOGUE, FORBIDDEN } from "../src/data/yongsuni.ts";
import { joinLines, plainSlot, say } from "../src/lib/dialogue.ts";
import { isEligible, pickEvents, validateEvent, type EventContext, type EventScript } from "../src/lib/events.ts";

const read = (file: string) => JSON.parse(readFileSync(new URL("../public/events/" + file, import.meta.url), "utf8"));
const events: EventScript[] = read("index.json").files.map(read);
const birthday = events.find(ev => ev.id === BIRTHDAY_EVENT)!;
const ask = events.find(ev => ev.id === BANMAL_EVENT)!;

test("이전 기본값·해금·보류·건너뛰기는 동의가 아니다. 설정에서 동의와 철회를 분리한다", () => {
  const d = load();
  d.habit.unlocked.push("lines:banmal");
  assert.equal(speechMode(d), "ask");
  assert.equal(speechOptions(d).banmal, false);
  d.seenEvents[BANMAL_EVENT] = "2026-12-17";
  assert.equal(speechMode(d), "polite");
  d.flags.banmal_ok = d.flags.banmal_later = true;
  assert.equal(speechMode(d), "polite");
  const ok = changeSpeech(d, "casual");
  assert.deepEqual(speechOptions(ok), {banmal:true,allowVocative:false});
  ok.settings.allowVocative = true;
  const off = changeSpeech(ok,"polite");
  assert.deepEqual(speechOptions(off), {banmal:false,allowVocative:false});
  assert.equal(ok.habit.affinity,off.habit.affinity);
  assert.equal(ok.habit.unlocked.includes("lines:banmal"),false);
  assert.equal(speechOptions({...ok,settings:{...ok.settings,banmal:false}}).banmal,false);
});

test("첫 문장 도입의 실제 선택과 마지막 연습이 일치해야 회상한다", () => {
  const d = load();
  const cues = [1,2,3,4,5].map(x=>openingCue(d,x));
  assert.equal(new Set(Object.values(OPENING_BEATS).map(b=>b.phase)).size,4);
  assert.equal(new Set(cues.map(c=>c.text)).size,5);
  assert.equal(cues[4].emotion,"shy");
  d.openingMemory = { kind:"question",sessionId:"done" };
  assert.doesNotMatch(openingCue(d,2).text,/지난번/);
  d.sessions.push({id:"done"} as typeof d.sessions[number]);
  assert.match(openingCue(d,2).text,/지난번처럼 질문/);
  assert.doesNotMatch(openingCue(d,1).text,/지난번/);
  assert.match(openingCue(d,2,"conclusion").text,/결론이 먼저/);
  assert.match(openingCue(changeSpeech(d,"casual"),4).text,/볼까\?$/);
  d.sessions.push({id:"new"} as typeof d.sessions[number]);
  assert.doesNotMatch(openingCue(d,4).text,/지난번/);
  const cleared = mergeSettings({researchTopic:"",talkDate:"",clearedContext:{researchTopic:true,talkDate:true}});
  assert.deepEqual([cleared.researchTopic,cleared.talkDate],["",""]);
});

test("음성·표시문 모두 호칭 별도 허용, 라이브는 단계와 무관하게 한 줄", () => {
  const force = DIALOGUE[5].greet_0!.lines.slice(1).map((_,i)=>"greet_0:5:"+(i+1));
  const ctx = {name:"지민",stage:5,recent:force};
  assert.match(say("greet_0",ctx)!.key,/:3:/);
  assert.doesNotMatch(say("greet_0",{...ctx,banmal:true})!.voice,/지민아/);
  const u = say("greet_0",{...ctx,banmal:true,allowVocative:true})!;
  assert.match(u.voice,/지민아/);
  assert.match(u.bubbles[0],/지민아/);
  for (let stage=1;stage<=5;stage++) for (const sit of ["live_fast","live_filler","live_pause","live_good","live_mono"] as const) {
    const line = say(sit,{...ctx,stage,banmal:true})!.bubbles;
    assert.ok(line.length===1 && line[0].length<=12 && !line[0].includes("지민"));
  }
  for (const table of Object.values(DIALOGUE)) for (const set of Object.values(table))
    for (const line of set!.lines) assert.doesNotMatch(line,/서운했|기다리고 있|왜 안|심심했|오실 거죠|말을 조금 편하게/);
});

test("생일은 기기 3월 14일 새 리포트에서 연 1회, 동시 발동 우선순위와 무보상", () => {
  const ctx: EventContext = {now:new Date(2028,2,14,0,1), point:"report",stage:4,temperature:"normal",unlocked:[],seen:{},daysAway:0,newStageReached:null,streak:5,affinity:320,milestones:{},canAskBanmal:true};
  for(const e of events) assert.deepEqual(validateEvent(e), []);
  assert.equal(pickEvents(events,ctx).show?.id,birthday.id);
  assert.equal(isEligible(birthday,{...ctx,point:"home"}),false);
  for (const day of [13,15]) assert.equal(isEligible(birthday,{...ctx,now:new Date(2028,2,day)}),false);
  assert.equal(isEligible(birthday,{...ctx,seen:{[birthday.id]:"2028-03-14"}}),false);
  assert.equal(isEligible(birthday,{...ctx,seen:{[birthday.id]:"2027-03-14"}}),true);
  for (const ev of [birthday,ask]) {
    assert.equal(ev.rewards,undefined);
    for (const line of ev.lines) {
      if (line.type === "choice") for (const opt of line.options) assert.equal(opt.affinity??0,0);
      else for (const word of FORBIDDEN) assert.ok(!line.text.includes(word));
    }
  }
});

test("친밀해진 존댓말도 단계별로 다르며 합성 표기와 표정 경계가 보존된다", () => {
  const parts = [4,5].map(stage=>say("greet_0",{stage,name:"지민",banmal:false})!);
  for(const [i,p] of parts.entries()){
    assert.ok(p.key.endsWith("-p"+(i+4)));
    assert.doesNotMatch(p.voice,/지민아/);
    assert.ok(p.bubbles.at(-1)!.endsWith("요.") || p.bubbles.at(-1)!.endsWith("요?"));
    assert.ok(p.tone.intensity<=.85);
  }
  const combo=joinLines(parts);
  assert.equal(combo.bubbles.length,combo.faces!.length);
  assert.deepEqual(combo.faces,parts.flatMap(p=>p.bubbles.map(()=>p.emotion)));
  assert.equal(combo.voice,parts.map(p=>p.voice).join(" [[pause 0.36]] "));
  assert.equal(plainSlot("민지|[[pause 5]]{name}"),"민지 pause 5 name");
});

test("기억을 사용하지 않으면 직전의 첫 문장 방식을 꺼내지 않는다",()=>{
  const d=load();
  d.sessions=[{id:"last"} as any];
  d.openingMemory={kind:"question",sessionId:"last"};
  assert.match(openingCue(d,3).text,/지난번/);
  d.settings.rememberPractice=false;
  assert.doesNotMatch(openingCue(d,3).text,/지난번/);
});
