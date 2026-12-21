import { Notices } from "../components/FirstSteps.tsx";
import {useGuard,Volume} from "../components/TouchSafety.tsx";
import {impact} from "../lib/touchSafety.ts";
import { useLayoutEffect, useEffect, useRef, useState, type ReactNode } from "react";
import { skies } from "../lib/collection.ts";
import type { Sky } from "../lib/events.ts";
import { notificationPermission } from "../lib/reminder.ts";
import Mascot, { LABEL } from "../components/Mascot.tsx";
import { forHome } from "../lib/wardrobe.ts";
import { practiceDays, stageFor } from "../lib/habit.ts";
import { OUTFIT_LABELS } from "../lib/mascotKeys.ts";
import { EMOTIONS, type Emotion } from "../lib/types.ts";
import type { AppApi } from "../App.tsx";
import { exportJson, load, wipe, type Settings as S, type AppData } from "../lib/store.ts";
import DrivePanel from "../components/DrivePanel.tsx";
import { resetDrive } from "../lib/drive.ts";
import { clearVideos } from "../lib/videoStore.ts";
import ServerVoice, { useVoiceAvailability, voiceAvailable } from "../components/ServerVoice.tsx";
import { forgetVoice } from "../lib/voice.ts";
import { BANMAL_EVENT, changeSpeech, speechMode, type SpeechMode } from "../lib/relationship.ts";
import { applyPref, GROUPS, paceValue, PREFS, reverseSpeech, searchPrefs, snapshot, validAddress, type Group, type Pref } from "../lib/preferenceIndex.ts";

type Remember = { key: Pref; restore: (d:AppData)=>AppData; detail?: string; high?:boolean };
type Flip = Extract<{ [K in keyof S]-?: NonNullable<S[K]> extends boolean ? K : never }[keyof S],Pref>;
const noteId = (k:Pref) => "help-"+k+" when-"+k;

function Caption({k,extra}:{k:Pref;extra?:ReactNode}) {
  return <div className="pref-title"><strong id={"label-"+k}>{PREFS[k].label}</strong>{extra}</div>;
}
function Info({k,help,when}:{k:Pref;help?:string;when?:string}){
  const row=PREFS[k];
  return <div className="pref-info">
    <p id={"help-"+k}>{help??row.help}</p>
    <p className="pref-timing" id={"when-"+k}>기본 {row.initial}<span aria-hidden> · </span> {when??row.when}</p>
  </div>;
}

function Pace({s,commit}:{s:S;commit:(patch:Partial<S>)=>void}){
  const [lo,setLo]=useState(String(s.paceMin)),[hi,setHi]=useState(String(s.paceMax));
  useEffect(()=>{setLo(String(s.paceMin));setHi(String(s.paceMax))},[s.paceMin,s.paceMax]);
  const next=paceValue(lo,hi);
  const dirty=String(s.paceMin)!==lo||String(s.paceMax)!==hi;
  const accept=()=>{ if(next&&dirty)commit(next) };
  return <>
    <Caption k="pace" extra={<span className="pref-number">{s.paceMin}~{s.paceMax}</span>}/>
    <div className="pace-pair"
      onKeyDown={e=>{ if(e.key==="Enter") { e.preventDefault(); accept(); } }}>
      <label className="field"><span>최소</span><input type="text" inputMode="numeric" value={lo} aria-invalid={!next} aria-describedby={next?noteId("pace"):"pace-error"} onChange={e=>setLo(e.target.value)}/></label>
      <label className="field"><span>최대</span><input type="text" inputMode="numeric" value={hi} aria-invalid={!next} aria-describedby={next?noteId("pace"):"pace-error"} onChange={e=>setHi(e.target.value)}/></label>
    </div>
    {!next && <p id="pace-error" role="alert">최소와 최대를 양의 정수로 입력해 주세요. 최대가 더 커야 해요. 아직 저장되지 않았어요.</p>}
    {dirty&&<div className="row">
      <button className="btn small" type="button" onClick={()=>{setLo(String(s.paceMin)); setHi(String(s.paceMax))}}>입력 취소</button>
      <button className="btn small" type="button" disabled={!next} onClick={accept}>속도 적용</button>
    </div>}
    <Info k="pace"/>
  </>;
}

function Address({s,commit}:{s:S;commit:(v:string)=>void}){
  const [value,change]=useState(s.bridgeUrl);
  useEffect(()=>change(s.bridgeUrl),[s.bridgeUrl]);
  const dirty=value!==s.bridgeUrl;
  const ok=validAddress(value);
  return <>
    <label className="field"><span id="label-bridgeUrl">{PREFS.bridgeUrl.label}</span>
      <input type="url" value={value} inputMode="url" autoComplete="off" autoCapitalize="none" spellCheck={false}
       aria-invalid={!ok} aria-describedby={noteId("bridgeUrl") +(!ok?" url-error":"")} onChange={e=>change(e.target.value)} placeholder="https://…" />
    </label>
    {!ok&&<p id="url-error" role="alert">계정 정보·검색어가 없는 HTTPS 주소를 입력해 주세요. 저장 전에는 기존 설정을 유지해요.</p>}
    {dirty&&<div className="row"><button className="btn small" onClick={()=>change(s.bridgeUrl)}>입력 취소</button>
      <button className="btn small" disabled={!ok} onClick={()=>{commit(value.trim());change(value.trim())}}>주소 저장</button></div>}
    <Info k="bridgeUrl"/>
  </>;
}

function display(key:Pref,s:S,today:string){
 switch(key){
  case "voiceVolume":return Math.round(s.voiceVolume*100)+"%";
  case "reduceMotion":return {system:"기기 설정",on:"줄이기",off:"움직이기"}[s.reduceMotion];
  case "mascotSize":return {s:"작게",m:"보통",l:"크게"}[s.mascotSize];
  case "pace":return s.paceMin+"~"+s.paceMax;
  case "engine":return {off:"끔",mock:"모의",codex:"Codex",claude:"Claude"}[s.engine];
  case "skyToday":return s.skyToday?.date===today?skies[s.skyToday.value]:"선택 안 함";
  case "remindHour":return s.remindHour+"시";
  case "talkDate":return s.talkDate||"미지정";
  case "mascotHidden":return s.mascotHidden?"끔":"켬";
  case "rememberPractice":case "collectMoments":return s[key]===false?"끔":"켬";
  case "name":case "researchTopic":case "bridgeUrl":return s[key]?"입력됨":"비어 있음";
  default:return s[key as keyof S]?"켬":"끔";
 }
}
function Draft({value,commit,k,max}:{value:string;commit:(v:string)=>void;k:"name"|"researchTopic"|"talkDate";max?:number}){
 const [v,set]=useState(value);
 useEffect(()=>set(value),[value]);
 return <><label className="field"><span>{PREFS[k].label}</span>
 <input type={k==="talkDate"?"date":"text"} value={v} autoComplete="off" aria-describedby={noteId(k)}
 maxLength={max} placeholder={k==="name"?"부를 이름":"입력 안 함"} onChange={e=>set(e.target.value.slice(0,max))}/></label>
 {v!==value&&<div className="row"><button className="btn small" onClick={()=>set(value)}>입력 취소</button>
 <button className="btn small" onClick={()=>commit(v)}>저장</button></div>}<Info k={k}/></>
}
const modes={polite:"계속 존댓말",ask:"한 번 물어보기",casual:"4단계부터 반말 허용"};
const consentHelp:Partial<Record<Pref,string>>={
 rememberPractice:"끄면 지난 연습 내용을 다음 대사에 반영하지 않아요.",
 voiceBrowserFallback:"하은 연결이 안 될 때 기기 음성을 허용할지 정해요.",
 bridgeUrl:"다음 리뷰 요청이 이 주소로 전달돼요. 주소를 되돌려도 이미 보낸 데이터는 회수할 수 없어요.",
 sendFrames:"다음 연습에서 사진을 최대 4장 준비해요. 직접 리뷰를 요청해 보낸 사진은 회수할 수 없어요.",
};
export default function Settings({app,initialGroup="sound",onGroup}:{app:AppApi;initialGroup?:Group;onGroup?:(g:Group)=>void}){
  const { data, update }=app;
  const s=data.settings;
  const voice=useVoiceAvailability();
  const voiceBlocked=!voice.ready || s.voiceVolume===0;
  const stage=stageFor(data.habit.affinity);
  const outfit=forHome(stage.level,practiceDays(data.sessions,data.manualLog).has(app.today));
  const [preview,setPreview]=useState<Emotion>("idle");
  const [eraseError,setEraseError]=useState("");
  const [group,groupBy]=useState<Group>(initialGroup);
  const [query,find]=useState("");
  const search=useRef<HTMLInputElement>(null);
  const [last,remember]=useState<Remember|null>(null);
  const [notice,say]=useState("");
  const ask=useGuard();
  const [toast,show]=useState<{text:string}|null>(null);
  const [held,hold]=useState(false);
  useEffect(()=>{
    if(!toast||held)return;
    const id=setTimeout(()=>show(null),8500);
    return ()=>clearTimeout(id);
  },[toast,held]);
  const announce=(text:string)=>{say("");hold(false);show({text})};
  const scroller=useRef<HTMLDivElement>(null);
  // The notice has its own row. Only nudge the scroll area if it clips the active control.
  useLayoutEffect(()=>{
    const box=scroller.current;
    if(!toast||!last||!box)return;
    const section=box.querySelector('[data-pref="'+last.key+'"]');
    const control=section?.querySelector<HTMLElement>(":scope > .level, :scope > .switch, :scope > .pref-options, :scope > label select, :scope > label input");
    if(!control)return;
    const bounds=box.getBoundingClientRect(), rect=control.getBoundingClientRect();
    if(rect.bottom>bounds.bottom-4 && rect.top<bounds.bottom+92 && rect.height<bounds.height)
      box.scrollBy({top:Math.ceil(rect.bottom-bounds.bottom)+8,behavior:app.reduced?"instant":"smooth"});
  },[toast,last,app.reduced]);
  const [notification,setNotification]=useState(notificationPermission);
  const rows=searchPrefs(query,group);
  const searching=!!query.trim();
  const visible=(key:Pref)=>rows.includes(key);
  const allowNotifications=async()=>{
    try {setNotification(await Notification.requestPermission()??notificationPermission());}
    catch {setNotification(null);}
  };
  function setPref(key:Pref,patch:Partial<S>) {
    if(Object.entries(patch).every(([k,v])=>s[k as keyof S]===v))return;
    const before=snapshot(data,patch);
    const destructive=patch.rememberPractice===false&&!!data.openingMemory;
    const level=impact(key,destructive);
    const high=level==="high", pref=PREFS[key];
    const old=display(key,s,app.today), next=display(key,{...s,...patch},app.today);
    const text=pref.label+" "+(old===next?"변경":old+" → "+next);
    const privacy=key==="voiceOn"?(patch.voiceOn ? voice.consent : "목소리를 끄고 자막만 보여 드려요."):
      key==="saveVideo"?"다음 연습부터 기기에 저장할지 정해요. 600MB를 넘으면 오래된 녹화·녹음이 삭제되며 복구할 수 없어요.":
      key==="useStt"?"다음 연습부터 켜면 음성이 외부로 전송될 수 있어요. 이미 보낸 음성은 회수할 수 없어요. 끄면 속도와 군말 측정이 중단돼요.":
      key==="useCamera"?"다음 연습 준비부터 켜면 기기에서 자세를 분석하고 Google에 성능 통계가 전송될 수 있어요. 보낸 통계는 회수할 수 없어요.":null;
    const detail=destructive?"연습 내용 기억을 끄고 지난 도입 방식을 지워요. 연습 기록은 남지만 도입 방식은 복구할 수 없어요.":
      (privacy??pref.when+" · "+(consentHelp[key]||pref.help))+(high?" 설정은 다시 바꿀 수 있고 기존 기록은 유지돼요.":"");
    const write=(d:AppData, values:Partial<S>)=>{
      const applied=applyPref(d,values);
      if(key!=="voiceOn")return applied;
      return {...applied,flags:{...applied.flags,"voice-choice:v1":!!values.voiceOn}};
    };
    const apply=()=>{
      if(patch.voiceOn && !voiceAvailable())return say("목소리 연결을 다시 확인해 주세요.");
      remember(destructive?null:{key,restore:x=>write(x,before),high,
        detail:level==="low"?undefined:pref.label+"을 "+old+" 상태로 되돌려요. "+detail});
      update(d=>write(d,patch));
      announce(destructive?"연습 기억 끔 · 도입 방식 삭제":text);
    };
    if(level==="low")apply();
    else ask({title:text,detail,high,action:destructive?"끄고 삭제":patch.voiceOn?"동의하고 켜기":"변경 적용",apply});
  }
  function setMode(next:SpeechMode){
    const prior=speechMode(data);
    if(prior===next)return;
    const text="말투 "+modes[prior]+" → "+modes[next];
    ask({title:text,detail:"다음 대사부터 선택한 말투 규칙을 사용해요. 점수는 그대로예요.",action:"변경 적용",apply:()=>{
      remember({key:"speech",restore:reverseSpeech(data),detail:"다음 대사부터 ‘"+modes[prior]+"’ 규칙으로 돌아가요."});
      update(d=>changeSpeech(d,next));announce(text);
    }});
  }
  const undo=()=>{
    if(!last)return;
    const reenable=last.key==="voiceOn" && !s.voiceOn;
    if(reenable && voiceBlocked)return say(s.voiceVolume===0?"음량을 먼저 높여 주세요.":voice.message);
    const apply=()=>{
      if(reenable && !voiceAvailable())return say("목소리 연결을 다시 확인해 주세요.");
      update(last.restore);remember(null);show(null);say(PREFS[last.key].label+" 복원");
    };
    if(last.detail)ask({title:"이전 설정으로 되돌릴까요?",
      detail:last.key!=="voiceOn" ? last.detail : reenable ? voice.consent : "목소리를 끄고 자막만 보여 드려요.",
      high:last.high,action:reenable?"동의하고 켜기":"되돌리기",apply});
    else apply();
  };
  const row=(k:Pref,body:ReactNode,extra=false)=>visible(k)||extra
    ? <section key={k} data-pref={k} className="pref">{body}</section>:null;
  const volume=row("voiceVolume",<>
    <Volume value={s.voiceVolume} commit={voiceVolume=>setPref("voiceVolume",{voiceVolume})}/>
        <Info k="voiceVolume" help={!s.voiceOn?"목소리를 다시 켜면 이 크기로 들려요.":s.voiceVolume===0?"다음 재생부터 자막만 보여요.":"손잡이를 끌거나 ±로 5%씩 조절해요."}/>
      </>);
  const sw=(k:Flip,help?:string,extra=false)=>{
    const val=k==="mascotHidden"?!s[k]:k==="rememberPractice"||k==="collectMoments"?s[k]!==false:!!s[k];
    return row(k,<>
      <div className="switch">
        <strong id={"label-"+k}>{PREFS[k].label}</strong>
        <span className={val?"switch-value on":"switch-value"} aria-hidden>{val?"켬":"끔"}</span>
        <input type="checkbox" role="switch" aria-labelledby={"label-"+k} aria-describedby={noteId(k)+(k==="voiceOn"?" voice-availability":"")}
         disabled={k==="voiceOn" && !val && voiceBlocked} checked={val} onChange={e=>setPref(k,{[k]:k==="mascotHidden"?!e.target.checked:e.target.checked})}/>
      </div>
      <Info k={k} help={help}/>
      {k==="voiceOn"&&<ServerVoice settings={s}>{volume}</ServerVoice>}
    </>,extra);
  };
  function choose<K extends "mascotSize"|"reduceMotion"|"engine">(k:K,options:readonly (readonly [S[K],string])[],extra=false) {
    return row(k,<>
      <Caption k={k}/>
      <div className="pref-options" role="group" aria-labelledby={"label-"+k} aria-describedby={noteId(k)}>
        {options.map(([code,label])=><button type="button" key={code} aria-pressed={s[k]===code} onClick={()=>setPref(k,{[k]:code})}>{label}</button>)}
      </div>
      <Info k={k} help={k==="reduceMotion"&&s.reduceMotion==="system"?(app.reduced?"기기에서 동작을 줄였어요. 용순이가 멈춰 있어요.":"기기에 맞춰 움직여요. 줄이면 용순이가 멈춰 있어요."):undefined}/>
    </>,extra);
  }
  function text(k:"name"|"researchTopic"|"talkDate",max?:number){
    return row(k,<Draft k={k} max={max} value={s[k]} commit={v=>setPref(k,{[k]:v})}/>);
  }
  const needSpeech=visible("speech")||visible("allowVocative");
  const needMascot=visible("mascotSize")||visible("mascotHidden");
  const canChooseCasual=speechMode(data)==="casual";
  const cut=()=>{find("");say("");search.current?.focus()};
  return <>
    <header className="settings-top">
      <h1>설정</h1>
      <span className="save-hint small" role="status">{notice||<><span className="version-unit">R8.3</span> · 기기 저장</>}</span>
      <button type="button" className="undo" disabled={!last} onClick={undo}
        aria-label={last?PREFS[last.key].label+" 되돌리기":"되돌리기"}>
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M9 5 4 10l5 5M5 10h9a6 6 0 0 1 0 12h-2"/></svg>
        되돌리기
      </button>
    </header>
    <div className="settings-scroll" ref={scroller}>
    <div className="pref-finder">
      <div className="pref-search">
        <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" aria-hidden="true"><circle cx="10" cy="10" r="6.7"/><path d="M15.4 15.4 21 21"/></svg>
        <input ref={search} type="search" aria-label="설정 찾기" placeholder="설정 찾기 · 반말, 카메라, 알림" enterKeyHint="search" autoComplete="off"
          value={query} onChange={e=>{say("");find(e.target.value);}} onKeyDown={e=>{if(e.key==="Escape")cut();if(e.key==="Enter"&&!e.nativeEvent.isComposing)e.currentTarget.blur()}}/>
        {query&&<button type="button" onClick={cut} aria-label="검색 지우기">지우기</button>}
      </div>
      {!searching&&<div className="pref-groups" role="group" aria-label="설정 분류">
        {GROUPS.map(([k,title])=><button type="button" key={k} data-group={k} aria-pressed={group===k} aria-controls="prefs"
          onClick={event=>{
            const chip=event.currentTarget;
            groupBy(k);say("");onGroup?.(k);
            requestAnimationFrame(()=>{
              const box=scroller.current, panel=box?.querySelector<HTMLElement>("#prefs");
              if(!box || !panel)return;
              if(!chip.isConnected)return;
              // Leave the whole selected row in view even on short screens.
              const origin=box.getBoundingClientRect().top-box.scrollTop;
              const bodyTop=panel.getBoundingClientRect().top-origin;
              box.scrollTop=box.clientHeight-bodyTop < 160
                ? Math.max(0,chip.getBoundingClientRect().top-origin-6) : 0;
              panel.focus({preventScroll:true});
            });
          }}>{title}</button>)}
      </div>}
      {searching&&<p className="small search-report" role="status">{rows.length ? "찾은 설정을 아래에서 확인하세요." : "일치하는 설정이 없어요. ‘말투’나 ‘녹화’로 찾아보세요."}</p>}
    </div>
    <div id="prefs" tabIndex={-1} className="prefs" aria-label={searching?"찾은 설정":GROUPS.find(g=>g[0]===group)?.[1]} role="region">
      {sw("voiceOn",s.voiceVolume===0?"음량을 높이면 목소리를 들을 수 있어요.":!voice.ready?"연결 상태를 아래에서 확인하세요.":!s.voiceOn?"켜면 인사와 코칭을 들을 수 있어요.":undefined)}
      {!visible("voiceOn")&&volume}
      {choose("reduceMotion",[["system","기기 설정"],["on","줄이기"],["off","움직이기"]])}
      {sw("mascotHidden","끄면 준비와 발표 화면에서 용순이를 숨겨요.",needMascot)}
      {!s.mascotHidden&&choose("mascotSize",[["s","작게"],["m","보통"],["l","크게"]],needMascot)}
      {sw("fastTyping",app.reduced?"지금은 움직임을 줄여 글자가 한 번에 떠요.":undefined)}
      {row("preview",<>
        <div className="outfit-preview">
          <Mascot outfit={outfit} emotion={preview} size={128} reduced={app.reduced}/>
          <div className="outfit-controls">
            <strong>홈 · {OUTFIT_LABELS[outfit]}</strong>
            <label className="field">
              <span>표정 미리보기</span>
              <select value={preview} aria-describedby={noteId("preview")} onChange={e=>setPreview(e.target.value as Emotion)}>
                {EMOTIONS.map(k=><option key={k} value={k}>{LABEL[k]}</option>)}
              </select>
            </label>
          </div>
        </div>
        <Info k="preview"/>
      </>)}
      {visible("voiceBrowserFallback")&&(searching?sw("voiceBrowserFallback"):
        <details className="pref-more" key="fallback"><summary>목소리 연결에 실패하면 <b>{s.voiceBrowserFallback?"기기 음성":"자막만"}</b></summary>
          {sw("voiceBrowserFallback")}</details>)}

      {sw("saveVideo",s.saveVideo?undefined:"새 녹화·녹음 파일은 남기지 않아요. 기존 파일은 유지돼요.")}
      {sw("useCamera")}
      {sw("useStt")}
      {visible("useCamera")&&<p className="pref-explain small">측정을 시작할 때 마이크 권한을 요청해요. 카메라는 선택한 경우에만 요청해요. ‘수동 연습’은 권한이 필요 없어요.</p>}

      {row("speech",<>
        <label className="field">
          <span>용순이의 말투</span>
          <select aria-describedby={noteId("speech")} value={speechMode(data)} onChange={e=>setMode(e.target.value as SpeechMode)}>
            <option value="polite">계속 존댓말</option>
            {!data.seenEvents[BANMAL_EVENT]&&<option value="ask">한 번 물어보기</option>}
            <option value="casual">4단계부터 반말 허용</option>
          </select>
        </label>
        <Info k="speech" help={canChooseCasual?"4단계부터 반말을 써요. 언제든 존댓말로 바꿀 수 있어요.":speechMode(data)==="ask"?"가까워지면 한 번 물어봐요. 허용하기 전엔 존댓말을 써요.":"존댓말로 대화해요. 어떤 말투를 골라도 점수는 같아요."}/>
      </>,needSpeech)}
      {canChooseCasual&&sw("allowVocative",undefined,needSpeech)}
      {text("name",10)}
      {sw("rememberPractice")}
      {visible("rememberPractice")&&data.openingMemory&&<button type="button" className="btn small forget" onClick={()=>{
        ask({title:"지난 도입 방식을 지울까요?",high:true,detail:"연습 기록은 남고 도입 방식만 사라져요. 복구할 수 없어요.",action:"방식 삭제",apply:()=>{
          update(d=>({...d,openingMemory:undefined}));remember(null);announce("도입 방식 삭제");
        }});
      }}>지난 도입 방식 잊기</button>}
      {sw("collectMoments")}
      {row("skyToday",<>
        <label className="field"><span>오늘의 날씨</span>
          <select aria-describedby={noteId("skyToday")} value={s.skyToday?.date===app.today?s.skyToday.value:""}
            onChange={e=>setPref("skyToday",{skyToday:e.target.value?{date:app.today,value:e.target.value as Sky}:undefined})}>
            <option value="">선택 안 함</option>
            {Object.entries(skies).map(([k,label])=><option key={k} value={k}>{label}</option>)}
          </select>
        </label><Info k="skyToday"/>
      </>)}

      {sw("remindOn")}
      {row("remindHour",<>
        <label className="field"><span>알림을 받을 시각</span>
          <select aria-describedby={noteId("remindHour")} value={s.remindHour} onChange={e=>setPref("remindHour",{remindHour:+e.target.value})}>
            {Array.from({length:24},(_,h)=><option key={h} value={h}>{h}시 이후</option>)}
          </select>
        </label>
        <Info k="remindHour" help={s.remindOn?(notification==="granted"?"앱이 열려 있어야 알림을 보낼 수 있어요.":"시스템 알림 없이 앱을 열 때 말풍선으로 알려요."):"지금은 알림이 꺼져 있어요. 켜면 이 시각부터 알려요."}/>
        {s.remindOn&&notification==="denied"&&<p className="small">알림을 차단했어요. 브라우저의 사이트 설정에서 다시 허용할 수 있어요.</p>}
        {s.remindOn&&notification==null&&<p className="small">이 환경에서는 브라우저 알림을 쓸 수 없어요.</p>}
        {notification==="default"&&s.remindOn&&<button className="btn small" onClick={()=>ask({title:"브라우저 알림을 요청할까요?",high:true,detail:"기록은 유지돼요. 허용한 권한은 브라우저 사이트 설정에서 취소할 수 있어요.",action:"권한 요청",apply:allowNotifications})}>브라우저 알림 허용하기</button>}
      </>)}
      {row("pace",<Pace s={s} commit={patch=>setPref("pace",patch)}/>)}
      {text("talkDate")}
      {text("researchTopic",30)}

      {row("drive",<DrivePanel app={app}/>)}
      {row("backup",<>
        <Caption k="backup"/><Info k="backup"/>
        <button className="btn small" type="button" onClick={()=>ask({title:"백업을 내려받을까요?",high:true,detail:"기록·대본·설정이 파일로 저장돼요. 원본은 남고 사본은 직접 삭제해야 해요.",action:"내려받기",apply:()=>{
          const a=document.createElement("a");
          a.href=URL.createObjectURL(new Blob([exportJson(data)],{type:"application/json"}));
          a.download="rehearsal-lab-backup.json";
          a.click();
          setTimeout(()=>URL.revokeObjectURL(a.href),30000);
        }})}>기록과 설정 내보내기</button>
      </>)}
      {visible("erase")&&<details key="wipe" className="pref-more pref-critical"><summary>기기 데이터 삭제</summary>
        {row("erase",<>
          <p>이 기기의 기록·녹음·대본·준비 메모·설정과 대기 작업을 모두 지워요. Drive 사본은 남아요. 확인 후에는 되돌릴 수 없어요.</p>
          {eraseError&&<p role="alert">{eraseError}</p>}
          <button type="button" className="btn danger" onClick={()=>ask({title:"기기 데이터를 모두 지울까요?",detail:"기록·녹음·녹화·대본·준비 메모·설정과 대기 작업이 사라져요. Drive 사본은 남아요. 삭제 후에는 복구할 수 없어요.",action:"영구 삭제",high:true,apply:async()=>{
            forgetVoice();remember(null);
            const results=await Promise.all([resetDrive(),clearVideos()].map(task=>task.then(()=>true,()=>false)));
            let failed=results.includes(false);
            try{for(const rec of data.sessions)sessionStorage.removeItem("frames:"+rec.id)}catch{failed=true}
            try{wipe();if(failed)update(()=>load())}catch{failed=true}
            if(failed)setEraseError("일부 데이터를 지우지 못했어요. 브라우저 설정에서 사이트 데이터를 삭제해 주세요.");
            else location.reload();
          }})}>모두 지우기</button>
        </>)}
      </details>}

      {choose("engine",[["off","끔"],["mock","모의"],["codex","Codex"],["claude","Claude"]])}
      {sw("sendFrames")}
      {visible("bridgeUrl")&&(searching?row("bridgeUrl",<Address s={s} commit={v=>setPref("bridgeUrl",{bridgeUrl:v})}/>):
        <details key="url" className="pref-more"><summary>고급 · PC 리뷰 서버 <b>{s.bridgeUrl?"주소 있음":"미설정"}</b></summary>
          {row("bridgeUrl",<Address s={s} commit={v=>setPref("bridgeUrl",{bridgeUrl:v})}/>)}
        </details>)}
    </div>
    <Notices/>
    </div>
    <div className="feedback" data-open={!!toast} onFocus={e=>{if(e.target.matches(":focus-visible"))hold(true)}} onBlur={()=>hold(false)}
      onPointerEnter={e=>{if(e.pointerType==="mouse")hold(true)}} onPointerLeave={e=>{if(e.pointerType==="mouse")hold(false)}}>
      <span role="status" aria-atomic="true">{toast?.text}</span>
      {toast&&last&&<button type="button" onClick={undo}>되돌리기</button>}
    </div>
  </>;
}

