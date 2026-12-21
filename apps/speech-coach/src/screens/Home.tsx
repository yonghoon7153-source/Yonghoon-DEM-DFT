import { FirstSteps, PracticeGuide, Notices } from "../components/FirstSteps.tsx";
import { dialogueEnded } from "../mascot/smile.ts";
import { forHome } from "../lib/wardrobe.ts";
import { speechOptions } from "../lib/relationship.ts";
import { practiceCopy } from "../data/homePractice.ts";
import { todaysPrep } from "../components/PrepNotes.tsx";
import { VoicePrompt } from "../components/ServerVoice.tsx";
import { reminderDue } from "../lib/reminder.ts";
import { useEffect, useLayoutEffect, useMemo, useState } from "react";
import type { AppApi } from "../App.tsx";
import Mascot from "../components/Mascot.tsx";
import { MemoryNotice } from "../components/MemoryAlbum.tsx";
import Bubbles from "../components/Bubbles.tsx";
import { dialogueTurn, say, contextVars, type Utterance } from "../lib/dialogue.ts";
import { homeSituation, keptLine, noteHomeLine } from "../lib/homeLine.ts";
import { savedMeasurement, speechCopy } from "../lib/coachingChoice.ts";
import { critiqueById } from "../data/kb.ts";
import { useVoiceLine } from "../components/useVoiceLine.ts";
import LabIcon from "../components/LabIcon.tsx";
import { checkVoice, unlockAudio } from "../lib/voice.ts";
import { STAGES, addDays, speechBlend, currentStreak, daysSinceLast, pickMission, practiceDays, stageFor, temperature, todayState } from "../lib/habit.ts";

const WD = ["일", "월", "화", "수", "목", "금", "토"];

export default function Home({ app }: { app: AppApi }) {
  const { data, today, update, go, reduced } = app;

  const s = data.settings;
  const days = useMemo(() => practiceDays(data.sessions,data.manualLog), [data.sessions,data.manualLog]);
  const streak = currentStreak(days, today);
  const stage = stageFor(data.habit.affinity);
  const next = STAGES.find(step => step.min > data.habit.affinity);
  const remaining = next ? next.min - data.habit.affinity : 0;
  const progress = next ? Math.round(100 * (data.habit.affinity - stage.min) / (next.min - stage.min)) : 100;
  const bondHint = next ? `‘${next.name}’까지 ${remaining}점` : "가장 가까운 사이예요";
  const temp = temperature(days, today);
  const measured = savedMeasurement(data);
  const mission = pickMission(data.sessions, today, data.habit.pendingComeback, measured);
  const state = todayState(data.sessions, data.manualLog, today, mission.id);
  const doneToday = state !== "open";
  const [voicePrompt,showVoicePrompt]=useState(false);
  const [talking, setTalking] = useState(false);
  const [overlay, setOverlay] = useState<"first" | "guide" | null>(null);
  const first = !data.sessions.length && !data.manualLog?.length && !data.flags["welcome:v2"];
  const { title, hint } = practiceCopy(mission);
  const prep = todaysPrep(app);

  const [utt] = useState<Utterance | null>(() => {
    const away = daysSinceLast(data.habit, today);
    const firstToday = data.lastGreetDate !== today;
    const drift = stage.level < data.habit.peakLevel && (away ?? 0) <= 1; // 식은 뒤 돌아와 연습 중 — 서운함만
    const rem = reminderDue({ now: new Date(), today, on: s.remindOn, hour: s.remindHour, practicedToday: doneToday, lastPracticeDate: data.habit.lastPracticeDate, lastRemindDate: data.lastRemindDate ?? null });
    const sit = homeSituation({ done: doneToday, comeback: data.habit.pendingComeback, reminder: rem.due && data.sessions.length ? rem.situation : null, firstToday, drift, daysAway: data.sessions.length ? away : null });
    const tomorrow = pickMission(data.sessions, addDays(today, 1), false, measured);
    const ctx = dialogueTurn({ stage: stage.level, blendPrev: speechBlend(data.habit.affinity), temperature: temp, name: s.name, ...speechOptions(data), recent: data.recentLines, keep: keptLine(data.homeLines, today, sit), vars: { ...contextVars({ topic: s.researchTopic.trim() ? prep.topic || s.researchTopic : undefined, talkDate: s.talkDate, today, lastIssue: s.rememberPractice === false ? undefined : critiqueById(data.sessions[data.sessions.length - 1]?.findings[0]?.id ?? "")?.title }), qn: prep.questions.length || "", mission: mission.title.replace(/^오늘은 /, "").replace(/ 하나만$/, ""), stage: stage.name, streak: streak >= 2 ? streak : "", done: state === "met" ? title : "", next: practiceCopy(tomorrow).title } });
    // The mission is already beside the coach. Give the greeting its own turn.
    return say(sit, ctx);
  });

  const firstGreet = useState(() => data.lastGreetDate !== today)[0];
  const v = useVoiceLine(s);
  useLayoutEffect(() => {
    if (utt && firstGreet && data.flags["voice-choice:v1"]) v.playLines(utt.lines, stage.level); // 음성은 그날 첫 인사에만
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (utt) update((d) => noteHomeLine(d, today, utt.key));
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(()=>{
    if(voicePrompt && s.voiceOn){
      showVoicePrompt(false);
      document.querySelector<HTMLButtonElement>(".coach-sound")?.focus();
      if(utt && s.voiceVolume>0) void v.playLines(utt.lines,stage.level);
    }
  },[voicePrompt,s.voiceOn]);

  const voiceAction = v.pending ? "준비 중 · 취소" : v.speaking ? "읽기 멈추기" : v.visible !== null ? "다시 듣기" : "목소리 듣기";
  const source = v.unavailable ? "text" : v.source;
  const sourceLabel = source === "recorded" ? "하은 녹음" : source === "browser" ? "기기 음성"
    : source === "text" ? "자막만 표시" : "";
  const day = new Date(today + "T12:00:00");
  const listenLabel = s.voiceOn ? voiceAction : "목소리 듣기";

  function listen() {
    if (!s.voiceOn) {
      if (s.voiceVolume>0) void checkVoice();
      return showVoicePrompt(true);
    }
    if (v.pending || v.speaking) return v.halt();
    unlockAudio();
    if (utt) void v.playLines(utt.lines, stage.level);
  }

  function begin() {
    v.halt();
    if (first) setOverlay("first");
    else go({ name: "live", missionId: mission.id });
  }

  return (
    <>
      <header className="top">
        <h1><img className="lab-mark" src="icons/icon.svg" width="40" height="40" alt="" />리허설 랩</h1>
        <MemoryNotice app={app} onOpen={v.halt} />
        <time className="day-mark" dateTime={today}>{day.getMonth()+1}월 {day.getDate()}일 {WD[day.getDay()]}요일</time>
      </header>

      <section className="stage home-window" aria-labelledby="today-title">
        <div className="home-scene">
          <dl className="home-habit" aria-label="용순이와 나의 연습">
            <div>
              <dt><LabIcon name="heart" size={28}/><span>친밀도</span></dt>
              <dd>{stage.name}</dd>
            </div>
            <div>
              <dt><LabIcon name="streak" size={28}/><span>연속 연습</span></dt>
              <dd>
                {streak}일<span aria-hidden="true" className="streak-short"> 연속</span>
                {data.habit.bestStreak > 0 && <small>최고 {data.habit.bestStreak}일</small>}
              </dd>
            </div>
            <div>
              <dt><LabIcon name="clock" size={28}/><span>오늘</span></dt>
              <dd>{{ open: mission.minutes + "분", practiced: "연습 완료", met: "미션 완료" }[state]}</dd>
            </div>
          </dl>
          <div className="stage-cast" role="group" aria-label="용순이">
            {utt && <div className="stage-talk">
              <Bubbles bubbles={utt.bubbles} speed={reduced ? "none" : s.fastTyping ? "fast" : "normal"}
                onTalking={setTalking} visible={v.visible} onIndex={v.setIndex} />
              <div className="home-voice">
                {(!s.voiceOn || s.voiceVolume > 0) &&
                  <button type="button" className="coach-sound" aria-label={listenLabel} title={listenLabel}
                    aria-haspopup={s.voiceOn ? undefined : "dialog"}
                    aria-describedby={sourceLabel ? "home-voice-source" : undefined} onClick={listen}>
                    {v.pending || v.speaking
                      ? <svg width="22" height="22" aria-hidden="true" viewBox="0 0 22 22"><rect x="4" y="4" width="14" height="14" rx="3" fill="currentColor"/></svg>
                      : <LabIcon name="sound" size={23}/>}
                    <span>{listenLabel}</span>
                  </button>}
                {sourceLabel && <span id="home-voice-source" role="status" data-voice-source={source}>{sourceLabel}</span>}
              </div>
            </div>}
            <Mascot immediateOutfit entryFront outfit={forHome(stage.level, doneToday)}
              emotion={v.pending ? "idle" : utt?.faces?.[v.index] ?? utt?.emotion ?? "idle"}
              afterLine={dialogueEnded(v, talking, utt?.lines.length ?? 0)}
              nextEmotion={v.pending ? utt?.emotion : v.speaking ? utt?.faces?.[v.index + 1] : undefined}
              talking={v.visible === null && talking} voiceLevel={v.voiceLevel} size={176} reduced={reduced} />
          </div>
          <div className="home-bond">
            <div className="bar" role="progressbar" aria-label="친밀도 단계 진행률" aria-valuetext={bondHint}
              aria-valuemin={0} aria-valuemax={100} aria-valuenow={progress}>
              <span style={{width: progress + "%"}}/>
            </div>
            <span>{bondHint}</span>
          </div>
        </div>
        <div className="today-practice">
          <p className="practice-length">
            <LabIcon name={doneToday ? "star" : "mission"} size={26}/>
            {state === "met" ? "오늘 미션 완료" : state === "practiced" ? "오늘 연습 완료 · 더 해 볼 미션" : data.habit.pendingComeback ? "다시 만난 날" : "오늘의 미션"}
          </p>
          <h2 id="today-title"><span>{title}</span></h2>
          <p className="practice-line">{first ? speechCopy().first : hint}</p>
          <button type="button" className="btn big primary begin-today" aria-haspopup={first ? "dialog" : undefined}
            onClick={begin}>
            <LabIcon name="play" size={21}/>{doneToday ? "한 번 더 연습하기" : "오늘 연습 시작"}
          </button>
        </div>
      </section>
      {source === "text" && s.voiceOn && <p role="status" className="muted">지금은 자막으로 안내하고 있어요. 연결을 확인한 뒤 다시 들어 보세요.</p>}
      {voicePrompt && !s.voiceOn && <VoicePrompt volume={s.voiceVolume} close={()=>showVoicePrompt(false)} enable={()=>{
        unlockAudio();
        update(d=>({...d,flags:{...d.flags,"voice-choice:v1":true},settings:{...d.settings,voiceOn:true}}));
      }}/>}
      {overlay === "first" && <FirstSteps app={app} missionId={mission.id} close={()=>setOverlay(null)} />}
      {overlay === "guide" && <PracticeGuide close={()=>setOverlay(null)} />}
      <Notices onGuide={()=>{v.halt();setOverlay("guide")}} />
    </>
  );
}
