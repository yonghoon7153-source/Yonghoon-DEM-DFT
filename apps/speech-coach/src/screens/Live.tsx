import { critiqueById } from "../data/kb.ts";
import { practiceCopy } from "../data/homePractice.ts";
import { PrepNotes } from "../components/PrepNotes.tsx";
import ReviewDialog from "../components/ReviewDialog.tsx";
import { missingNotice, NO_SPEECH, speechCopy, speechOpen, usable, type Measurement } from "../lib/coachingChoice.ts";
import { forAudience, wardrobeFor } from "../lib/wardrobe.ts";
import { reviewerCue, openingCue, speechOptions, type Opening } from "../lib/relationship.ts";
import { dialogueTurn, say, speaksCasually } from "../lib/dialogue.ts";
import { opened } from "../lib/deviceGates.ts";
import { keepAfterSave } from "../lib/keepRecords.ts";
// 라이브 — 전문가 청중 모드(1순위) + 실시간 지표 + 용순이 넛지 (30초에 1번 이하 · 질문 카드 중엔 숨김).

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import type { AppApi } from "../App.tsx";
import { LIVE_SIZES } from "../lib/mascotKeys.ts";
import Mascot from "../components/Mascot.tsx";
import { Sensor, countFillers, type Snapshot } from "../lib/sense.ts";
import { PERSONAS, personaById, type Question } from "../data/personas.ts";
import { BUILTIN_TALKS, LEVELS, GENERAL, generalQuestions } from "../data/talks.ts";
import { countsAsPracticeDay, manualCredit, COMEBACK_MISSION, MISSIONS, applySession, currentStreak, measurable, pickMission, practiceDays, RULES, stageFor, missionHow, missionMet, speechBlend } from "../lib/habit.ts";
import { paceState } from "../lib/pace.ts";
import { axisScores, ruleFindings } from "../lib/score.ts";
import { coach, coachingText, liveLine, type Cue } from "../data/coaching.ts";
import { useVoiceLine } from "../components/useVoiceLine.ts";
import type { VoiceLine } from "../lib/voicePacing.ts";
import { unlockAudio } from "../lib/voice.ts";
import { liveJudge, liveMetrics, type ChipKey, type LampKey } from "../lib/loop.ts";
import { requestScreenLock, releaseScreenLock } from "../lib/media.ts";
import { RECORD_FAILED, RECORD_UNSUPPORTED, STORAGE_FAILED } from "../lib/recording.ts";
import { ScriptPad } from "../components/DrivePanel.tsx";
import { cancelSources } from "../lib/drive.ts";
import { saveVideo } from "../lib/videoStore.ts";
import type { Emotion, QAAnswer, SessionRecord, TimelineEvent } from "../lib/types.ts";

type Phase = "setup" | "starting" | "failed" | "live" | "saving" | "manualDone" | "paused";

export default function Live({ app, missionId, reprise, script, devices }: { app: AppApi; missionId?: string; reprise?: { personaId: string; talkId: string; topic?: string; difficulty?: string }; script?: boolean; devices?:boolean }) {
  const { data, update, go, today, reduced } = app;
  const [choosing,setChoosing]=useState(!!devices);
  // 이미 고르고 온 주제와 청중은 한 줄로 보여 주고, ‘바꾸기’를 눌러야 고르는 칸을 편다.
  const [picked,setPicked]=useState(!!devices && !!reprise);
  const [localOnly,setLocalOnly]=useState(false);
  const s = localOnly ? {...data.settings,voiceOn:false,sendFrames:false} : data.settings;
  const [phase, setPhase] = useState<Phase>("setup");
  const [opening, setOpening] = useState<Opening>();
  const [talkId, setTalkId] = useState(() => BUILTIN_TALKS.find(t => t.id === reprise?.talkId)?.id ?? (data.flags["talk:last-free"] ? "free" : BUILTIN_TALKS[0].id));
  const [personaId, setPersonaId] = useState(() => PERSONAS.find(p => p.id === reprise?.personaId)?.id ?? "advisor");
  const [ownKw, setOwnKw] = useState<string>(() => {
    try { return localStorage.getItem("rehearsal-lab/own-kw") ?? ""; } catch { return ""; }
  });
  const canHear = speechOpen(), words = speechCopy(canHear);
  const [stt,setStt]=useState(s.useStt && canHear);
  const [cam, setCam] = useState(s.useCamera);
  const measures = usable({camera:cam, speech:stt});
  // 고른 방식으로 잴 수 없는 미션이면 준비 화면에서 바로 바꾼다. 기기를 다시 켜면 처음 미션으로 돌아온다.
  const planned = [...MISSIONS, COMEBACK_MISSION].find((m) => m.id === missionId);
  const mission = planned && !measurable(planned, measures) ? pickMission(data.sessions, today, data.habit.pendingComeback, measures) : planned;
  const tip = mission && critiqueById(mission.critique);
  const [snap, setSnap] = useState<Snapshot | null>(null);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [nudge, setNudge] = useState<Cue & { line: string } | null>(null);
  const [lastCue,setLastCue]=useState<Cue|null>(null);
  const nextCue=useRef(coach());
  const liveKeys=useRef<string[]>([]);
  const mute=useRef(false); // 이번 연습에서 목소리가 안 나왔다
  const [autoVoice,setAutoVoice]=useState(false);
  const [topic,setTopic]=useState(reprise?.topic??"");
  const [difficulty,setDifficulty]=useState(reprise?.difficulty??"normal");
  const level=LEVELS.find(x=>x.id===difficulty)??LEVELS[1];
  const research=talkId==="research";
  const [emotion, setEmotion] = useState<Emotion>("listening");
  // waiting = 목소리로 읽는 동안. 측정을 멈춰 두고 ‘답변 시작’을 눌러 다시 이어지면 사라진다.
  const [question, setQuestion] = useState<{ q: Question; at: number; waiting?: { intro: string; lines: VoiceLine[] } } | null>(null);
  const video = useRef<HTMLVideoElement>(null);
  const sensor = useRef<Sensor | null>(null);
  const lastNudge = useRef(-99);
  const lastQ = useRef(-99);
  const asked = useRef<Set<string>>(new Set());
  const qa = useRef<QAAnswer[]>([]);
  const qaRanges = useRef<{ from: number; to: number }[]>([]);
  const timeline = useRef<TimelineEvent[]>([]);
  const frames = useRef<string[]>([]);
  const wake = useRef<WakeLockSentinel | null>(null);
  const attempt = useRef(0);
  const info = useRef<HTMLDivElement>(null);
  const setup = useRef<HTMLDivElement>(null);
  const audience = useRef<HTMLHeadingElement>(null);
  const [manual, setManual] = useState(false);
  const [pauseReason, setPauseReason] = useState("");
  const [manualSeconds, setManualSeconds] = useState(0);
  const paused = phase === "paused";

  const releaseWake = () => {
    const lock = wake.current;
    wake.current = null;
    void releaseScreenLock(lock);
  };

  const discard = () => {
    attempt.current++;
    const sn = sensor.current;
    sensor.current = null;
    sn?.stop();
    releaseWake();
  };

  const talk = BUILTIN_TALKS.find((t) => t.id === talkId) ?? BUILTIN_TALKS[0];
  const keywords = [...talk.keywords, ...ownKw.split(/[,\n]/).map((x) => x.trim()).filter(Boolean)];
  const specialist = personaById(personaId);
  const persona=research?specialist:{...specialist,...GENERAL[personaId],style:"",questions:generalQuestions(personaId)};
  const plannedMinutes = mission?.minutes ?? talk.minutes;
  const plannedSec = plannedMinutes * 60;
  const paceGoal = { min: s.paceMin, max: s.paceMax };
  const stage = stageFor(data.habit.affinity).level;
  // 말투는 연습마다 한 번만 정한다. 화면의 짧은 말과 멈추고 듣는 문장의 높임말이 어긋나지 않는다.
  const [turn] = useState(() => dialogueTurn({ stage, blendPrev: speechBlend(data.habit.affinity), name: s.name, ...speechOptions(data) }));
  const casual = speaksCasually(turn);
  const speaker = `용순이 · ${persona.name} 역할`;
  const prepOutfit = wardrobeFor(stage, forAudience(personaId));
  const [sessionOutfit, setSessionOutfit] = useState(prepOutfit);
  const baseCue = (personaId==="reviewer"?reviewerCue:openingCue)(data,stage,opening);
  const cue=research?baseCue:{...baseCue,text:opening==="question"?"청중이 궁금해할 질문 하나로 시작해 볼까요?" : opening==="conclusion"?"가장 중요한 결론부터 한 문장으로 말해 보세요.":persona.questions[0].text};
  const prepFace = cue.emotion;
  const preparation = useVoiceLine(s);

  useEffect(()=>{
    if(phase!=="setup"){
      const target=document.querySelector<HTMLElement>(".screen-live h1")??document.querySelector<HTMLElement>(".screen-live");
      if(target){target.tabIndex=-1;target.focus({preventScroll:true})}
    }
  },[phase]);

  const interrupt = (reason: string) => {
    const sn = sensor.current;
    if (!sn) return;
    attempt.current++;
    sn.disconnect();
    releaseWake();
    setSnap(null);
    setNudge(null);
    setPauseReason(reason);
    setWarnings([]);
    if (sn.started) setPhase("paused");
    else {
      discard();
      setPhase("setup");
    }
  };

  useEffect(() => {
    const hide = () => interrupt("다른 화면으로 이동해 장치와 녹화를 멈췄어요.");
    const visibility = () => { if (document.hidden) hide(); };
    window.addEventListener("pagehide", hide);
    document.addEventListener("visibilitychange", visibility);
    return () => {
      window.removeEventListener("pagehide", hide);
      document.removeEventListener("visibilitychange", visibility);
      discard();
    };
  }, []);

  useLayoutEffect(() => {
    if (phase !== "live") return;
    if (video.current) sensor.current?.attachPreview(video.current);
    // 구형 Safari의 vh는 주소창 높이를 포함한다. 회전 잠금이나 방향 권한은 필요 없다.
    const root = info.current?.closest<HTMLElement>(".live");
    if (!root) return;
    try { if (window.CSS?.supports?.("height", "100dvh")) return; }
    catch { /* 창 높이를 직접 반영한다. */ }
    const fit = () => root.style.setProperty("--usable-height", `${window.innerHeight}px`);
    fit();
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [phase]);

  useLayoutEffect(() => {
    if (info.current) info.current.scrollTop = 0;
  }, [question?.q.id, warnings.length]);

  useEffect(()=>{
    const area=setup.current;
    if(!area)return;
    // Native details can open at the very bottom of the preparation scrollport.
    const reveal=(event:Event)=>{
      const item=event.target;
      if(!(item instanceof HTMLDetailsElement) || !item.open)return;
      const box=area.getBoundingClientRect(), bounds=item.getBoundingClientRect();
      if(bounds.top<Math.max(0,box.top) || bounds.bottom>Math.min(innerHeight,box.bottom)-8)
        item.scrollIntoView({block:"start"});
    };
    area.addEventListener("toggle",reveal,true);
    return ()=>area.removeEventListener("toggle",reveal,true);
  },[phase]);

  // 시작·재시도·재연결 탭에서만 장치를 연다. 효과나 visibilitychange는 권한을 요청하지 않는다.
  const start = (withoutDevices = false, options:Measurement={camera:cam,speech:stt},deviceOnly=!!data.flags["local-only:v1"]&&!options.camera&&!options.speech) => {
    if (phase === "starting" || sensor.current?.running || document.hidden) return;
    setPauseReason("");
    preparation.stop();
    setLastCue(null);
    try { localStorage.setItem("rehearsal-lab/own-kw", ownKw); } catch { /* 사설 모드 */ }
    setWarnings([]);
    // Freeze on an explicit start, including time-only mode. Keep it on pause/retry.
    if (phase === "setup") {
      setSessionOutfit(prepOutfit);
      setLocalOnly(!withoutDevices && deviceOnly);
      if(deviceOnly)setAutoVoice(false);
    }
    if(autoVoice && !withoutDevices && !deviceOnly) unlockAudio();
    if(!history.state?.practiceGuard)history.pushState({practiceGuard:true},"","#live");
    setPhase("starting");
    setManual(withoutDevices);
    const id = ++attempt.current;
    const sn: Sensor = sensor.current ?? new Sensor({
      manual: withoutDevices,
      useCamera: options.camera,
      useStt: options.speech && canHear,
      record: s.saveVideo,
      keywords,
      onTick: setSnap,
      onWarning: (message) => {
        if (sensor.current === sn) setWarnings((prev) => prev.includes(message) ? prev : [...prev, message]);
      },
      onInterrupted: interrupt,
    });
    sensor.current = sn;
    const current = () => attempt.current === id && sensor.current === sn;
    const failed = (messages: string[]) => {
      if (!current()) return;
      sn.disconnect();
      setWarnings(messages);
      setPauseReason("다시 연결하지 못했어요. 여기까지 연습한 내용은 마칠 수 있어요.");
      if (sn.started) setPhase("paused");
      else { discard(); setPhase("failed"); }
    };
    void sn.start().then(async ({ status, warnings }) => {
      if (!current() || status === "cancelled") return;
      if (status === "failed") return failed(warnings);
      setWarnings((prev) => [...new Set([...warnings, ...prev])]);
      setQuestion((asking) => asking?.waiting ? { q: asking.q, at: asking.at } : asking);
      setPhase("live");
      const lock = await requestScreenLock();
      if (current()) wake.current = lock;
      else void releaseScreenLock(lock);
    }).catch(() => failed(["측정을 시작하지 못했어요. 브라우저 설정과 장치 연결을 확인하고 다시 시도해 주세요."]));
  };

  // Automatic playback is opt-in for this session. Never reopen devices
  // without a user gesture, including after a failed or cancelled clip.
  const listenTo=(cue:Cue)=>{
    setLastCue(cue);
    interrupt("코칭을 듣는 동안 측정을 멈췄어요. 준비되면 이어서 하기를 눌러 주세요.");
    unlockAudio();
    preparation.play(coachingText(cue.kind,casual),cue.face,stage);
  };
  useEffect(()=>{
    if(autoVoice && s.voiceOn && s.voiceVolume>0 && phase==="live" && nudge && !question &&
       !manual && sensor.current?.running && sensor.current.micOk && snap && !snap.speaking &&
       snap.silenceSec>=1.2 && !document.hidden) listenTo(nudge);
  },[autoVoice,phase,nudge,question,snap?.speaking,Math.floor((snap?.silenceSec??0)*5)]);
  // 자동 듣기를 켠 연습에서는 질문도 코칭처럼 멈추고 읽는다. 안 나오는 목소리 때문에 두 번 멈추지는 않는다.
  const readsQuestions = opened("spokenQuestions");
  const aloud = () => readsQuestions && autoVoice && s.voiceOn && s.voiceVolume>0 && !mute.current;
  const ask = (q: Question) => {
    const sn = sensor.current;
    if (!sn) return;
    asked.current.add(q.id);
    lastQ.current = sn.now();
    setNudge(null);
    const intro = aloud() ? say("before_question", { ...turn, recent: liveKeys.current, vars: { role: persona.name } }) : null;
    if (!intro) return setQuestion({ q, at: lastQ.current });
    liveKeys.current.push(intro.key);
    setLastCue(null);
    interrupt("질문을 듣는 동안 측정을 멈췄어요. ‘답변 시작’을 누르면 그때부터 답변 시간을 재요.");
    const lines = [...intro.lines, { text: q.text, emotion: "question" }];
    setQuestion({ q, at: sn.now(), waiting: { intro: intro.bubbles.join(" "), lines } });
    unlockAudio();
    preparation.playLines(lines, stage);
  };
  useEffect(() => {
    if (!question?.waiting) return;
    if (preparation.unavailable || preparation.source === "text") mute.current = true;
    else if (preparation.speaking) mute.current = false;
  }, [question, preparation.unavailable, preparation.source, preparation.speaking]);
  // 발화가 재개되면 침묵 안내를 즉시 걷는다.
  useEffect(() => {
    if (snap?.speaking && nudge?.kind==="pause") setNudge(null);
  }, [snap?.speaking, nudge]);
  useEffect(() => {
    if (!nudge) return;
    const id = window.setTimeout(() => setNudge(null), 8500);
    return () => clearTimeout(id);
  }, [nudge]);

  // 실시간 규칙 — 1초마다
  useEffect(() => {
    if (phase !== "live" || !snap || !sensor.current?.running) return;
    const t = snap.t;
    if (question) {
      setEmotion("listening");
      return;
    }
    setEmotion(snap.speaking && snap.level > 0.5 ? "nod" : "listening");
    // 자동 질문은 난이도에 따라 발화 사이에만 낸다. 멈추고 읽을 때는 마지막 말의 글자가 도착하도록 코칭처럼 1.2초를 기다린다.
    if (!manual && !nudge && t-lastNudge.current>=15 && t<plannedSec-25 && t >= plannedSec * level.first && t - lastQ.current >= level.gap && (level.id!=="easy"||asked.current.size===0) && !snap.speaking && snap.silenceSec > (aloud() ? 1.2 : 0.8)) {
      const text = sensor.current!.reliableTranscript().toLowerCase();
      const pool = persona.questions.filter((q) => !asked.current.has(q.id));
      const hit = pool.find((q) => q.triggers.some((w) => text.includes(w.toLowerCase())));
      const q = hit ?? pool[0];
      if (q) {
        timeline.current.push({ t: Math.round(t), kind: "question", text: q.text, ref: q.links[0] });
        if (s.sendFrames) {
          const f = sensor.current!.grabFrame();
          if (f && frames.current.length < 4) frames.current.push(f);
        }
        return ask(q);
      }
    }
    if (t-lastQ.current<15) return;
    const transcript=sensor.current.reliableTranscript().trim().toLowerCase();
    const missing=snap.sttOk && transcript ? keywords.find(k=>!transcript.includes(k.toLowerCase())) : undefined;
    const u=nextCue.current(snap,plannedSec,s.paceMin,s.paceMax,!manual && sensor.current.micOk,missing);
    if(u){
      lastNudge.current=t;
      const short=liveLine(u.kind,{...turn,recent:liveKeys.current},missing);
      if(short)liveKeys.current.push(short.key);
      setNudge({...u,line:short?.bubbles[0]??u.text});
      timeline.current.push({ t:Math.round(t),kind:"nudge",text:u.text,ref:u.tip });
    }
  }, [snap?.t && Math.floor(snap.t)]); // eslint-disable-line react-hooks/exhaustive-deps

  const askNow = () => {
    const pool = persona.questions.filter((q) => !asked.current.has(q.id));
    const q = pool[Math.floor(Math.random() * pool.length)];
    if (q) ask(q);
  };

  const endAnswer = () => {
    if (!question || !sensor.current) return;
    const to = sensor.current.now();
    const { text, first5s, trusted } = sensor.current.textSince(question.at);
    const f5 = Object.values(countFillers(first5s.split(" ").slice(0, 8).join(" "))).reduce((a, b) => a + b, 0);
    qa.current.push({ questionId: question.q.id, question: question.q.text, durationSec: Math.round(to - question.at), transcript: text, fillersFirst5s: text && trusted ? f5 : null });
    qaRanges.current.push({ from: question.at, to });
    setQuestion(null);
    setEmotion("nod");
  };

  const finish = () => {
    preparation.stop();
    if ((phase !== "live" && !paused) || !sensor.current?.started) {
      discard();
      return go({ name: "home" });
    }
    if (question && !question.waiting) endAnswer(); // 듣기만 하고 끝낸 질문은 답변으로 남기지 않는다
    if (manual) {
      setManualSeconds(Math.floor(sensor.current.now()));
      discard();
      return setPhase("manualDone");
    }
    setPhase("saving");
    if (s.sendFrames && frames.current.length < 4) {
      const f = sensor.current.grabFrame();
      if (f) frames.current.push(f);
    }
    const sn = sensor.current;
    const summary = { ...sn.stop(qaRanges.current), paceGoal };
    sensor.current = null;
    releaseWake();
    attempt.current++;
    const transcript = sn.transcript();
    const id = `s${Date.now().toString(36)}`;
    const rec: SessionRecord = {
      measurement:{camera:cam,speech:stt,localOnly},
      id,
      startedAt: new Date(Date.now() - summary.durationSec * 1000).toISOString(),
      date: today,
      talkId, topic:topic.trim().slice(0,80), difficulty,
      personaId,
      missionId: mission?.id,
      isComebackMission: mission?.id === COMEBACK_MISSION.id,
      summary,
      visual: cam ? sn.visualSummary() : undefined,
      findings: ruleFindings(summary, qa.current),
      axes: axisScores(summary, qa.current),
      timeline: [...timeline.current, ...sn.timeline].sort((a, b) => a.t - b.t),
      transcript,
      qa: qa.current,
    };
    if (mission) rec.missionMet = missionMet(mission, rec);
    if (frames.current.length) {
      try { sessionStorage.setItem(`frames:${id}`, JSON.stringify(frames.current)); } catch { /* 저장소가 막혀도 분석은 유지한다. */ }
    }
    update((d) => {
      const before = d.sessions.filter((x) => x.date === today);
      const days = practiceDays([...d.sessions, rec],d.manualLog);
      const g = applySession(d.habit, { session: rec, sessionsToday: before, streakAfter: currentStreak(days, today), recent: d.sessions }, today);
      rec.affinityGained = g.gained;
      return {
        ...d,
        habit: g.state,
        sessions: [...d.sessions, rec],
        openingMemory: s.rememberPractice !== false && opening ? { kind: opening, sessionId: id } : undefined,
        flags: { ...d.flags, [`levelup:${id}`]: g.leveledUp, [`unlocks:${id}`]: g.newUnlocks.length > 0, "talk:last-free": talkId === "free" },
        eventQueue: d.eventQueue,
      };
    });
    // 연결이 끊긴 구간은 별도 파일로 저장한다. 서로 다른 MP4/WebM 헤더를 이어 붙이지 않는다.
    if (s.saveVideo) void sn.recordings().then(async (results) => {
      const clips = results.filter((blob): blob is Blob => !!blob);
      let media: SessionRecord["video"];
      let evicted: string[] = [];
      let notice: string | undefined;
      if (!clips.length) notice = typeof MediaRecorder === "function" ? RECORD_FAILED : RECORD_UNSUPPORTED;
      else {
        try {
          const result = await saveVideo(id, clips[0], clips.slice(1));
          if (result.saved) {
            media = { key: id, bytes: clips.reduce((sum, file) => sum + file.size, 0), mime: clips[0].type, parts: clips.length };
            evicted = result.evicted;
            await cancelSources(evicted).catch(() => { notice = "Drive 대기 목록은 다음 전송 때 다시 확인해요."; });
            if (results.length !== clips.length) notice = "일부 구간은 저장하지 못했어요. 저장된 구간만 재생할 수 있어요.";
          } else notice = "녹화가 보관 한도인 600 MB를 넘었어요. 다음에는 연습을 짧게 나눠 주세요.";
        } catch { notice = STORAGE_FAILED; }
      }
      update((d) => ({
        ...d,
        sessions: d.sessions.map((x) => x.id === id ? { ...x, video: media, recordingNotice: notice }
          : evicted.includes(x.id) ? { ...x, video: undefined } : x),
      }));
    });
    void keepAfterSave(data, today, update, id);
    go({ name: "report", id, fresh: true });
  };

  const active=["live","paused","starting","saving"].includes(phase);
  useLayoutEffect(()=>{
    if(!active){
      if(history.state?.practiceGuard)history.replaceState(null,"","#live");
      return;
    }
    const warn=(e:BeforeUnloadEvent)=>{e.preventDefault();e.returnValue=""};
    const back=()=>{
      if(!history.state?.practiceGuard) history.pushState({practiceGuard:true},"","#live");
      if(phase==="saving")return;
      if(phase==="starting" && sensor.current?.started){
        interrupt("연습을 잠시 멈췄어요.");
        return;
      }
      if(window.confirm(phase==="starting"?"장치 연결을 취소하고 나갈까요?":
        "연습을 끝내고 결과를 확인할까요? 취소하면 현재 연습을 계속해요."))finish();
    };
    window.addEventListener("beforeunload",warn);
    window.addEventListener("popstate",back);
    return ()=>{
      window.removeEventListener("beforeunload",warn);
      window.removeEventListener("popstate",back);
    };
  });
  function choose(camera:boolean,speech:boolean){
    setChoosing(false);
    setCam(camera);
    setStt(speech);
    update(d=>({...d,settings:{...d.settings,useCamera:camera,useStt:speech},
      flags:{...d.flags,"measurement:v1":true,"local-only:v1":!camera&&!speech}}));
    start(false,{camera,speech},!camera&&!speech);
  }
  const measuredBefore=data.flags["measurement:v1"]===true;
  if (phase === "setup")
    return (
      <>
        <div ref={setup} className="setup-content">
        <header className="top">
          <button className="btn ghost" onClick={() => go({ name: "home" })}>
            닫기
          </button>
          <h1>연습 준비</h1>
          <span />
        </header>
        {mission && (
          <section className="card mission">
            <div className="mission-head">
              <span className="meta">오늘의 미션 · {plannedMinutes}분</span>
              <button className="link to-free" onClick={()=>go({name:"live"})}>자유 연습으로 전환</button>
            </div>
            <h2>{practiceCopy(mission).title}</h2>
            <p>{missionHow(mission, paceGoal)}</p>
            {tip && <details className="mission-tools">
              <summary>오늘의 미션 팁</summary>
              <ul>{tip.fix.map(line=><li key={line}>{line}</li>)}</ul>
              <a href={`/#tips/${tip.id}`} target="_blank" rel="noopener">팁북에서 자세히 보기<span className="visually-off"> 새 창</span></a>
            </details>}
          </section>
        )}
        <section className="card audience">
          <div className="audience-head">
            <h2 tabIndex={-1} ref={audience}>들어 줄 사람</h2>
            {picked && <button type="button" className="link" aria-label="주제와 청중 바꾸기" onClick={()=>{
              setPicked(false);
              requestAnimationFrame(()=>audience.current?.focus());
            }}>바꾸기</button>}
          </div>
          {picked ? <p className="picked"><b>{persona.name}</b>{topic.trim() && <span>{topic.trim()}</span>}</p>
          : <div className="seg" role="group" aria-label="청중 선택">
            {PERSONAS.map((p) => (
              <button key={p.id} className={p.id === personaId ? "on" : ""} aria-pressed={p.id === personaId} onClick={() => {if(personaId!==p.id)preparation.stop();setPersonaId(p.id)}}>
                {research?p.name:GENERAL[p.id].name}
              </button>
            ))}
          </div>}
          <p className="muted small">{persona.role}. {persona.style}</p>
          <div className="opening-cue">
            {!s.mascotHidden && <Mascot immediateOutfit afterLine={preparation.visible !== null && !preparation.pending && !preparation.speaking} outfit={prepOutfit} emotion={prepFace} voiceLevel={preparation.voiceLevel} size={108} reduced={reduced} />}
            <div className="cue-copy">
            <p aria-live="polite">{cue.text}</p>
          {s.voiceOn && s.voiceVolume>0 && <button type="button" className="btn small ghost" onClick={()=>{
            if(preparation.pending || preparation.speaking)return preparation.halt();
            unlockAudio();
            void preparation.play(cue.text.replace(" …"," [[pause 0.25]] "),cue.emotion,stage);
          }}>{preparation.pending ? "준비 중 · 취소" : preparation.speaking ? "읽기 멈추기" : "코칭 한마디 듣기"}</button>}
            {s.voiceOn && s.voiceVolume>0 && (preparation.unavailable || preparation.source==="text" || preparation.source==="browser") &&
              <p className="small" role="status">{preparation.unavailable || preparation.source==="text" ? "자막만 표시 · 설정에서 목소리 연결을 확인해 주세요." : "기기 음성으로 재생"}</p>}
            </div>
          </div>
        </section>
        {!picked && <section className="card scenario">
          <h2>발표 상황</h2>
          <div className="seg" role="group" aria-label="발표 주제">
            {BUILTIN_TALKS.map((t) => (
              <button key={t.id} className={t.id === talkId ? "on" : ""} aria-pressed={t.id === talkId} onClick={() => {preparation.stop();setTalkId(t.id)}}>
                {t.title}{!mission && ` · ${t.minutes}분`}
              </button>
            ))}
          </div>
          <p className="muted small">{mission && `발표 상황을 바꿔도 미션 목표는 ${plannedMinutes}분이에요. `}{talk.note}</p>
          <label className="field"><span>발표 주제 (선택)</span>
            <input maxLength={80} placeholder="예: 동네 도서관을 더 편하게 쓰는 법" value={topic} onChange={e=>setTopic(e.target.value)} />
          </label>
          <h3>질문 난이도</h3>
          <div className="seg" role="group" aria-label="질문 난이도">
            {LEVELS.map(x=><button className={level.id===x.id?"on":""} aria-pressed={level.id===x.id} key={x.id} onClick={()=>setDifficulty(x.id)}>{x.title}</button>)}
          </div>
          <p className="small muted" role="status">{level.note} · 발화가 쉴 때만 자동으로 질문해요. 수동 연습에서는 직접 질문을 받으세요.</p>
        </section>}
        <section className="card talk-options" id="talk-options">
          <h2>대본과 핵심어</h2>
          <ScriptPad app={app} beginOpen={script} />
          <PrepNotes app={app} minutes={plannedMinutes} />

          <label className="field">
            <span>내 핵심어 (쉼표로)</span>
            <input value={ownKw} onChange={(e) => setOwnKw(e.target.value)} placeholder="예: 운영 시간, 좌석, 예약" />
          </label>
          <div className="seg" role="group" aria-label="첫 문장 방식">
            {(["question", "conclusion"] as const).map((kind) => (
              <button key={kind} className={opening === kind ? "on" : ""} aria-pressed={opening === kind}
                onClick={() => { preparation.stop(); setOpening(opening === kind ? undefined : kind); }}>
                {kind === "question" ? "질문부터" : "결론부터"}
              </button>
            ))}
          </div>
          <p className="muted small">선택은 자유예요. {s.rememberPractice === false ? "지금은 다음 연습에 기억하지 않아요." : "연습을 마치면 고른 방식만 다음 연습까지 이 기기에 기억해요."}</p>
        </section>
        {(!data.flags["local-only:v1"]||cam||stt) && s.voiceOn && s.voiceVolume>0 && <section className="card">
          <label className="switch"><input type="checkbox" checked={autoVoice} onChange={e=>setAutoVoice(e.target.checked)} aria-describedby="auto-explain"/>
            <span>이번 연습에서 {readsQuestions ? "코칭과 질문" : "코칭"} 자동으로 듣기</span></label>
          <p className="small muted" id="auto-explain">{readsQuestions
            ? "말을 1.2초 이상 쉴 때 안내나 질문이 있으면 측정과 녹화를 멈추고 읽어요. ‘이어서 하기’나 ‘답변 시작’으로 다시 시작하세요. 꺼 두면 자막만 나와요."
            : "마이크로 연습하다 1.2초 이상 쉬면 안내가 있을 때만 측정과 녹화를 멈추고 읽어요. ‘이어서 하기’로 다시 시작하세요. iPhone과 iPad에서는 질문이 글자로만 나와요. 꺼 두면 자막만 나와요."}</p>
        </section>}
        <section className="card device-notes">
          <label className="switch">
            <input id="device-choices" type="checkbox" aria-describedby="camera-use" checked={cam} onChange={(e) => setCam(e.target.checked)} />
            <span>카메라로 얼굴 방향 재기</span>
          </label>
          <p className="muted small" id="camera-use">
            카메라를 켜면 얼굴 방향·시선·미소·자세·손동작은 기기에서 분석하고, MediaPipe가 사용량과 성능 통계를 Google에 보내요.
          </p>
          <p className="muted small">
            시작할 때 {cam ? "카메라와 마이크를 요청해요. 하나만 허용해도 연습할 수 있어요." : "마이크만 요청해요."}
            {s.saveVideo ? " 허용한 영상이나 소리는 이 기기에 저장돼요. 설정에서 저장을 끌 수 있어요." : " 녹화와 녹음 저장은 꺼져 있어요."}
          </p>
          <p className="muted small">연습 흐름을 지키기 위해 설정은 연습을 닫은 뒤에 바꿀 수 있어요.</p>
          {canHear ? <>
            <label className="switch"><input type="checkbox" checked={stt} aria-describedby="stt-info" onChange={e=>setStt(e.target.checked)}/><span>이번 연습에서 받아쓰기 사용</span></label>
            <p id="stt-info" className="muted small">속도·군말·핵심어 분석에 사용해요. 브라우저가 Google·Apple 등으로 음성을 보낼 수 있어요.</p>
          </> : <p className="muted small">{NO_SPEECH}</p>}
          <a href="/privacy/" target="_blank" rel="noopener">개인정보처리방침</a> · <a href="/terms/" target="_blank" rel="noopener">이용약관</a>
        </section>
        </div>
        {choosing && <ReviewDialog title="어떻게 연습할까요?" cancel={()=>setChoosing(false)}>
          <p>{words.remember} 설정의 녹화·권한에서 바꿀 수 있어요.</p>
          <p className="small">마이크를 사용해요. {s.saveVideo?"녹음·녹화는 기기에 저장돼요.":"녹음·녹화 파일은 저장하지 않아요."} 코치 목소리는 별도 선택이에요.</p>
          <section>
            <h3>{words.full}</h3>
            <p id="full-note">{words.fullNote}</p>
            <button className="btn primary" aria-describedby="full-note" onClick={()=>choose(true,canHear)}>{words.fullStart}</button>
          </section>
          <section>
            <h3>소리 크기·멈춤·시간만 확인</h3>
            <p id="local-note">카메라와 받아쓰기 없이 기기에서 측정해요. 미션도 이 방식으로 이룰 수 있는 것만 나와요. 이번 연습과 결과는 자막만 제공해요.</p>
            <button className="btn" aria-describedby="local-note" onClick={()=>choose(false,false)}>마이크만으로 시작</button>
          </section>
          <button type="button" className="link" onClick={()=>{setChoosing(false);start(true)}}>수동 연습 · 기기 없이 시간과 질문만</button>
          {canHear && cam!==stt && <button className="btn" onClick={()=>choose(cam,stt)}>현재 선택으로 시작 · {cam?"카메라 통계":"받아쓰기 음성"} 전송 동의</button>}
          <a href="/privacy/" target="_blank" rel="noopener">개인정보처리방침</a>
        </ReviewDialog>}
        <section className="start-bar" aria-label="연습 시작">
          <p className="small mode-note" id="mode-note">{missingNotice({camera:cam,speech:stt})}{mission && mission !== planned && ` 미션은 ‘${practiceCopy(mission).title}’로 바꿨어요.`}</p>
          <button type="button" className="preflight" onClick={() => {
            document.getElementById("device-choices")?.focus({preventScroll:true});
            setup.current?.querySelector(".device-notes")?.scrollIntoView({block:"start"});
          }} aria-controls="device-choices">
            <span>{cam ? "카메라 + 마이크" : "마이크"} · {s.saveVideo ? "기기에 저장" : "저장 안 함"}{stt&&<span className="stt-hint"> · 받아쓰기(외부 전송 가능)</span>}</span>
            <span>기기 설정</span><span aria-hidden="true">›</span>
          </button>
          <button className="btn ghost" aria-label="수동 연습 · 기기 없이 시간과 질문만" onClick={() => start(true)}>수동 연습</button>
        <button className="btn primary big sticky" aria-haspopup={measuredBefore ? undefined : "dialog"} aria-describedby="mode-note" onClick={() => measuredBefore ? start() : setChoosing(true)}>
          {measuredBefore ? "측정 시작" : "측정 방식 선택"}
        </button>
        </section>
      </>
    );

  if (phase === "manualDone")
    return <section className="card session-status">
      <h1>수동 연습을 마쳤어요</h1>
      <p>{Math.floor(manualSeconds / 60)}분 {manualSeconds % 60}초 · 답한 질문 {qa.current.length}개</p>
      <p>저장하면 연습 1회로 남아요. {manualCredit(manualSeconds)}</p>
      <p className="muted small">시간과 답변 수만 기록해요. 발표를 측정하지 않아 리포트와 친밀도 점수는 없어요.</p>
      <button className="btn primary" onClick={()=>{
        update(d=>{
          const manualLog=[...(d.manualLog??[]),{date:today,seconds:manualSeconds,questions:qa.current.length}];
          const days=practiceDays(d.sessions,manualLog);
          return {...d,manualLog,habit:!countsAsPracticeDay(manualSeconds)?d.habit:{...d.habit,lastPracticeDate:today,decayAppliedThrough:today,absenceDecay:0,pendingComeback:false,bestStreak:Math.max(d.habit.bestStreak,currentStreak(days,today))}};
        });
        void keepAfterSave(data, today, update);
        go({name:"history"});
      }}>수동 기록 저장</button>
      <button className="btn ghost" onClick={() => go({ name: "home" })}>저장하지 않고 홈으로</button>
    </section>;

  if (phase === "failed" || paused) {
    const waiting = question?.waiting;
    return (
      <section className="card session-status">
        <h1>{waiting ? "질문이 들어왔어요" : paused ? "잠시 멈췄어요" : "측정을 시작할 수 없어요"}</h1>
        {paused && <p role="status">{pauseReason}</p>}
        {waiting && <div className="opening-cue asking">
          {!s.mascotHidden && <Mascot immediateOutfit outfit={sessionOutfit} emotion={(waiting.lines[preparation.index]?.emotion ?? "question") as Emotion} afterLine={preparation.visible!==null&&!preparation.speaking&&!preparation.pending} voiceLevel={preparation.voiceLevel} size={108} reduced={reduced}/>}
          <div className="cue-copy">
            <p className="meta">{speaker}</p>
            <p>{waiting.intro}</p>
            <h2>{question.q.text}</h2>
            {(preparation.unavailable || preparation.source==="text") && <p className="small" role="status">목소리를 불러오지 못했어요. 다음 질문부터는 멈추지 않고 글자로 보여 드릴게요.</p>}
            <button className="btn" onClick={()=>{
              if(preparation.pending||preparation.speaking)return preparation.halt();
              unlockAudio();preparation.playLines(waiting.lines,stage);
            }}>{preparation.pending||preparation.speaking?"읽기 멈추기":"다시 듣기"}</button>
          </div></div>}
        {paused && lastCue && <div className="opening-cue">
          {!s.mascotHidden && <Mascot immediateOutfit outfit={sessionOutfit} emotion={lastCue.face} afterLine={preparation.visible!==null&&!preparation.speaking&&!preparation.pending} voiceLevel={preparation.voiceLevel} size={108} reduced={reduced}/>}
          <div className="cue-copy"><p role="status">{coachingText(lastCue.kind,casual)}</p>
          {preparation.source==="text" && <p>음성 연결을 확인하거나 자막으로 이어 가세요.</p>}
          <button className="btn" onClick={()=>{
            if(preparation.pending||preparation.speaking)return preparation.halt();
            unlockAudio();void preparation.play(coachingText(lastCue.kind,casual),lastCue.face,stage);
          }}>{preparation.pending||preparation.speaking?"읽기 멈추기":"다시 듣기"}</button></div></div>}
        {paused && !manual && s.saveVideo && <p className="muted small">이어서 녹화하면 같은 기록 안에 구간별로 저장돼요.</p>}
        {warnings.length > 0 && <p role="alert" className="warn-box">{warnings.join(" ")}</p>}
        {!manual && (!waiting || warnings.length > 0) && <PermissionHelp camera={cam} mic />}
        <button className="btn primary big" onClick={() => start(manual)}>{waiting ? "답변 시작" : paused ? "이어서 하기" : "다시 시도"}</button>
        {!paused && <button className="btn" onClick={() => start(true)}>수동 연습</button>}
        <button className="btn ghost" onClick={finish}>{paused ? "여기까지 끝내기" : "기록 없이 나가기"}</button>
      </section>
    );
  }

  if (phase === "starting")
    return (
      <div className="card session-status">
        <p role="status">{cam ? "카메라와 마이크" : "마이크"} 연결을 확인하고 있어요.</p>
        {sensor.current?.started
          ? <button className="btn ghost" onClick={() => interrupt("다시 연결하기를 취소했어요.")}>재연결 취소</button>
          : <button className="btn ghost" onClick={finish}>기록 없이 나가기</button>}
      </div>
    );

  const hasCamera = !!sensor.current?.camOk;
  const hasMic = !!sensor.current?.micOk;
  const t = snap?.t ?? sensor.current?.now() ?? 0;
  const mm = `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
  const pace = paceState(snap?.pace20s, paceGoal);
  const shown = liveMetrics({ mic: hasMic, camera: hasCamera, speech: measures.speech });
  const judged = liveJudge(snap, paceGoal);
  const lampNames: Record<LampKey, string> = { attitude: "태도", breaks: "끊김", flow: "흐름" };
  const chips: Record<ChipKey, JSX.Element> = {
    pace: <li key="pace" className={pace === "na" || pace === "ok" ? pace : "warn"}>속도 <b>{snap?.pace20s == null ? "—" : Math.round(snap.pace20s)}</b><small>음절/분</small></li>,
    fillers: <li key="fillers" className={snap?.fillersLastMin == null ? "na" : snap.fillersLastMin >= 6 ? "warn" : "ok"}>군말 <b>{snap?.fillersLastMin ?? "—"}</b><small>/1분</small></li>,
    facing: <li key="facing" className={snap?.facing == null ? "na" : snap.facing ? "ok" : "warn"}>카메라 쪽 <b>{snap?.facing == null ? "—" : snap.facing ? "봄" : "안 봄"}</b></li>,
    volume: <li key="volume" className={snap?.rmsDb == null ? "na" : snap.speaking ? "ok" : ""}>소리 <b>{snap?.rmsDb == null ? "—" : snap.speaking ? "말함" : "조용"}</b></li>,
  };
  const counted = countsAsPracticeDay(t);
  const mode = manual ? "수동 연습" : !hasMic ? "카메라만" : !hasCamera ? "마이크만" : "카메라와 마이크";

  const mascot = !s.mascotHidden && (
    <div className="live-mascot" data-size={s.mascotSize}>
      <Mascot outfit={sessionOutfit} emotion={question ? (snap?.speaking ? "listening" : "question") : nudge?.face ?? emotion}
        presenting listenLevel={snap?.level ?? 0} size={LIVE_SIZES[s.mascotSize]} reduced={reduced} intensity={0.5} dim={!!question} />
    </div>
  );

  return (
    <div className="live">
      <h1 className="visually-off">발표 연습 중</h1>
      <div className="live-head">
        <div className="live-top">
          <span className={sensor.current?.recording ? "rec recording" : "rec"}>{sensor.current?.recording ? "● " : ""}{mm}</span>
          <span className="muted">{mode} · {sensor.current?.recording ? hasCamera ? "녹화 중" : "녹음 중" : "연습 중"} <span className="time-goal">목표 {plannedMinutes}분</span></span>
          {hasCamera && mascot}
        </div>
        {/* 오늘 이미 채웠으면 띄우지 않는다. 채운 뒤에도 자리를 지켜 화면이 움직이지 않게 한다. */}
        {!practiceDays(data.sessions, data.manualLog).has(today) && <div className="live-credit">
          <div className="bar" role="progressbar" aria-label="연속 기록에 들어가는 2분" aria-valuemin={0} aria-valuemax={RULES.minPracticeSec}
            aria-valuenow={Math.min(RULES.minPracticeSec, Math.floor(t))} aria-valuetext={counted ? "2분을 채웠어요" : `${mm}, 2:00부터 들어가요`}>
            <span style={{ width: `${Math.min(100, 100 * Math.floor(t) / RULES.minPracticeSec)}%` }} />
          </div>
          <span>{counted ? "2분 채웠어요" : "2:00부터 연속 기록"}</span>
        </div>}
      </div>
      <div className="live-stage">
        <div className={`camera-panel${hasCamera ? "" : " audio-mode"}`}>
          {hasCamera && <video ref={video} className="preview" playsInline muted autoPlay aria-label="내 카메라 미리보기" />}
          {!hasCamera && <span className="off-note">{speaker}{topic.trim() && <small>{topic.trim()}</small>}</span>}
          {!hasCamera && mascot}
        </div>
        <div className="live-info" ref={info} role="region" aria-label="연습 안내와 지표" tabIndex={0}>
          {data.prepMemo?.trim() && <details className="live-memo"><summary>준비 메모</summary><p>{data.prepMemo}</p></details>}
          {nudge && !question && <p className="bubble nudge" role="status">{nudge.line}
            {s.voiceOn && s.voiceVolume>0 && <button className="btn" onClick={()=>listenTo(nudge)}>멈추고 듣기</button>}</p>}
          {question && (
            <section className="qcard" role="region" aria-label="전문가 질문" aria-live="polite">
              <p className="meta">{speaker}</p>
              <h2>{question.q.text}</h2>
              <p className="muted small">결론 한 문장 → 근거 → 한계. 답변을 마치면 아래의 ‘답변 끝’을 눌러 주세요.</p>
            </section>
          )}
          {warnings.length > 0 && (
            <div className="warn-box small" role="status">
              {warnings.map((w) => <p key={w}>{w}</p>)}
              {(!hasMic || (cam && !hasCamera)) && <PermissionHelp camera={cam && !hasCamera} mic={!hasMic} />}
            </div>
          )}
          {manual && !question && <p className="muted">‘질문 받기’로 직접 연습해 보세요. 녹화나 자동 분석 없이 시간만 재요.</p>}
          {snap?.uncertain && !question && <p className="small" role="status">받아쓰기가 맞나요? 신뢰도가 낮거나 확인되지 않아 속도와 군말 판단을 보류했어요.</p>}
          {snap?.interim && <p className="interim">{snap.interim}</p>}
          {!manual && <div className={shown.lamps.length + shown.chips.length > 2 ? "live-metrics" : "live-metrics one-row"}>
            <ul className="lamps" aria-label="가벼운 판단">{shown.lamps.map((key) => (
              <li className={judged[key]} key={key}>{lampNames[key]} <b>{judged[key] === "ok" ? "좋아요" : judged[key] === "warn" ? "살펴요" : "—"}</b></li>
            ))}</ul>
            <ul className="chips" aria-label="실시간 지표">{shown.chips.map((key) => chips[key])}</ul>
          </div>}
        </div>
      </div>
      <div className="live-actions">
        <button className="btn" onClick={() => interrupt("연습을 잠시 멈췄어요.")}>멈춤</button>
        <button className="btn" disabled={!question&&asked.current.size>=persona.questions.length} onClick={question ? endAnswer : askNow}>{question ? "답변 끝" : asked.current.size>=persona.questions.length ? "질문 완료" : "질문 받기"}</button>
        <button className="btn primary" onClick={finish} disabled={phase === "saving"} aria-live="polite">{phase === "saving" ? "저장 중…" : "끝내기"}</button>
      </div>
    </div>
  );
}

function PermissionHelp({camera,mic}:{camera:boolean;mic:boolean}) {
  const inputs=camera ? mic ? "카메라와 마이크" : "카메라" : "마이크";
  return <details className="permission-help">
    <summary>{inputs} 허용 방법</summary>
    <p>Safari에서는 주소창의 페이지 메뉴(가가 또는 aA) → 웹사이트 설정에서 {inputs}를 ‘허용’으로 바꿔 주세요.</p>
    <p>Chrome과 삼성 인터넷에서는 주소창 옆 사이트 정보에서 {inputs} 권한을 확인해 주세요. Android 설정 → 앱 → 사용 중인 브라우저 → 권한도 확인해 주세요.</p>
    <p>다른 앱에서 연 링크라면 기본 브라우저로 열어 주세요. 연습 중이라면 ‘멈춤’을 누른 뒤 ‘이어서 하기’로 다시 연결할 수 있어요.</p>
  </details>;
}
