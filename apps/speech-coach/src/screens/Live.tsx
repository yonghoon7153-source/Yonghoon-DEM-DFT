import { openingCue, speechOptions, type Opening } from "../lib/relationship.ts";
// 라이브 — 전문가 청중 모드(1순위) + 실시간 지표 + 용순이 넛지 (20초에 1번 이하 · 질문 카드 중엔 숨김).

import { useEffect, useRef, useState } from "react";
import type { AppApi } from "../App.tsx";
import { LIVE_SIZES } from "../lib/mascotKeys.ts";
import Mascot from "../components/Mascot.tsx";
import { Sensor, countFillers, type Snapshot } from "../lib/sense.ts";
import { PERSONAS, personaById, type Question } from "../data/personas.ts";
import { BUILTIN_TALKS } from "../data/talks.ts";
import { COMEBACK_MISSION, MISSIONS, applySession, currentStreak, practiceDays, stageFor, missionMet } from "../lib/habit.ts";
import { axisScores, ruleFindings } from "../lib/score.ts";
import { say, type Utterance } from "../lib/dialogue.ts";
import { stopVoice } from "../lib/voice.ts";
import { liveJudge } from "../lib/loop.ts";
import { saveVideo } from "../lib/videoStore.ts";
import type { Emotion, QAAnswer, SessionRecord, TimelineEvent } from "../lib/types.ts";

type Phase = "setup" | "starting" | "failed" | "live" | "saving";

export default function Live({ app, missionId }: { app: AppApi; missionId?: string }) {
  const { data, update, go, today, reduced } = app;
  const s = data.settings;
  const mission = [...MISSIONS, COMEBACK_MISSION].find((m) => m.id === missionId);
  const [phase, setPhase] = useState<Phase>("setup");
  const [opening, setOpening] = useState<Opening>();
  const [talkId, setTalkId] = useState(data.flags["talk:last-free"] ? "free" : BUILTIN_TALKS[0].id);
  const [personaId, setPersonaId] = useState(mission?.audience ? "advisor" : "advisor");
  const [ownKw, setOwnKw] = useState<string>(() => (localStorage.getItem("rehearsal-lab/own-kw") ?? ""));
  const [cam, setCam] = useState(s.useCamera);
  const [snap, setSnap] = useState<Snapshot | null>(null);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [nudge, setNudge] = useState<Utterance | null>(null);
  const [emotion, setEmotion] = useState<Emotion>("listening");
  const [question, setQuestion] = useState<{ q: Question; at: number } | null>(null);
  const [paused, setPaused] = useState(false);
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

  const releaseWake = () => {
    const lock = wake.current;
    wake.current = null;
    void lock?.release().catch(() => undefined);
  };

  const discard = () => {
    const sn = sensor.current;
    sensor.current = null;
    sn?.stop();
    releaseWake();
  };

  const talk = BUILTIN_TALKS.find((t) => t.id === talkId) ?? BUILTIN_TALKS[0];
  const keywords = [...talk.keywords, ...ownKw.split(/[,\n]/).map((x) => x.trim()).filter(Boolean)];
  const persona = personaById(personaId);
  const plannedSec = (mission?.minutes ?? talk.minutes) * 60;
  const stage = stageFor(data.habit.affinity).level;
  const cue = openingCue(data, stage, opening);
  const ctx = { stage, name: s.name, ...speechOptions(data), recent: data.recentLines };

  // 화면 꺼짐 · 다른 앱으로 가면 멈춘다 (모바일 PWA 제약 · docs/02_prd.md §6.3)
  useEffect(() => {
    const f = () => {
      if (document.hidden && sensor.current) {
        if (!sensor.current.micOk) {
          discard();
          setPhase("setup");
          return;
        }
        sensor.current.pause(true);
        setPaused(true);
      }
    };
    document.addEventListener("visibilitychange", f);
    return () => document.removeEventListener("visibilitychange", f);
  }, []);

  useEffect(() => discard, []);

  const start = () => {
    stopVoice(); // 녹음 중엔 용순이 목소리 없음 (마이크 오염 방지 · 넛지는 글로만)
    localStorage.setItem("rehearsal-lab/own-kw", ownKw);
    setWarnings([]);
    setPhase("starting");
  };

  // 비디오가 마운트된 뒤 시작한다. 한 요청의 수명은 해당 Sensor 인스턴스와 같다.
  useEffect(() => {
    if (phase !== "starting") return;
    const sn = new Sensor({
      video: video.current,
      useCamera: cam,
      useStt: s.useStt,
      record: s.saveVideo,
      keywords,
      onTick: setSnap,
      onWarning: (w) => setWarnings((prev) => [...prev, w]),
    });
    sensor.current = sn;
    void sn.start().then(async ({ status, warnings }) => {
      if (sensor.current !== sn || status === "cancelled") return;
      setWarnings(warnings);
      if (status === "failed") {
        discard();
        setPhase("failed");
        return;
      }
      setPhase("live");
      try {
        const lock = await navigator.wakeLock?.request("screen");
        if (!lock) return;
        if (sensor.current === sn) wake.current = lock;
        else await lock.release();
      } catch { /* 화면 잠금은 선택 기능 */ }
    }).catch(() => {
      if (sensor.current !== sn) return;
      discard();
      setWarnings(["측정을 시작하지 못했어요. 기록은 남지 않아요."]);
      setPhase("failed");
    });
  }, [phase]); // eslint-disable-line react-hooks/exhaustive-deps

  // 발화가 재개되면 침묵 안내를 즉시 걷는다.
  useEffect(() => {
    if (snap?.speaking && nudge?.key.startsWith("live_pause:")) setNudge(null);
  }, [snap?.speaking, nudge]);
  useEffect(() => {
    if (!nudge) return;
    const id = window.setTimeout(() => setNudge(null), 5000);
    return () => clearTimeout(id);
  }, [nudge]);

  // 실시간 규칙 — 1초마다
  useEffect(() => {
    if (phase !== "live" || !snap || paused) return;
    const t = snap.t;
    if (question) {
      setEmotion("listening");
      return;
    }
    setEmotion(snap.speaking ? (snap.level > 0.5 ? "nod" : "listening") : snap.silenceSec > 4 ? "thinking" : "idle");
    // 질문: 계획 시간의 20% 뒤 · 45초 간격 · 낱말에 걸리면 그 질문
    if (t > plannedSec * 0.2 && t - lastQ.current >= 45 && !snap.speaking && snap.silenceSec > 0.8) {
      const text = sensor.current!.transcript().toLowerCase();
      const pool = persona.questions.filter((q) => !asked.current.has(q.id));
      const hit = pool.find((q) => q.triggers.some((w) => text.includes(w.toLowerCase())));
      const q = hit ?? (t - lastQ.current >= 90 ? pool[0] : undefined);
      if (q) {
        asked.current.add(q.id);
        lastQ.current = t;
        setNudge(null);
        setQuestion({ q, at: t });
        timeline.current.push({ t: Math.round(t), kind: "question", text: q.text, ref: q.links[0] });
        if (s.sendFrames) {
          const f = sensor.current!.grabFrame();
          if (f && frames.current.length < 4) frames.current.push(f);
        }
        return;
      }
    }
    if (t - lastNudge.current < 20 || t < 15) return;
    let sit: "live_fast" | "live_filler" | "live_pause" | "live_mono" | "live_good" | null = null;
    if (snap.pace20s !== null && snap.pace20s > s.paceMax + 40) sit = "live_fast";
    else if (snap.fillersLastMin !== null && snap.fillersLastMin >= 8) sit = "live_filler";
    else if (snap.silenceSec > 6) sit = "live_pause";
    else if (snap.speaking && snap.pace20s !== null && snap.pace20s >= s.paceMin && snap.pace20s <= s.paceMax && t - lastNudge.current > 60) sit = "live_good";
    if (sit) {
      const u = say(sit, ctx);
      if (u) {
        lastNudge.current = t;
        setNudge(u);
        timeline.current.push({ t: Math.round(t), kind: "nudge", text: u.bubbles.join(" ") });
      }
    }
  }, [snap?.t && Math.floor(snap.t)]); // eslint-disable-line react-hooks/exhaustive-deps

  const askNow = () => {
    const pool = persona.questions.filter((q) => !asked.current.has(q.id));
    const q = pool[Math.floor(Math.random() * pool.length)];
    if (!q || !sensor.current) return;
    asked.current.add(q.id);
    lastQ.current = sensor.current.now();
    setQuestion({ q, at: lastQ.current });
  };

  const endAnswer = () => {
    if (!question || !sensor.current) return;
    const to = sensor.current.now();
    const { text, first5s } = sensor.current.textSince(question.at);
    const f5 = Object.values(countFillers(first5s.split(" ").slice(0, 8).join(" "))).reduce((a, b) => a + b, 0);
    qa.current.push({ questionId: question.q.id, question: question.q.text, durationSec: Math.round(to - question.at), transcript: text, fillersFirst5s: f5 });
    qaRanges.current.push({ from: question.at, to });
    setQuestion(null);
    setEmotion("nod");
  };

  const finish = () => {
    if (phase !== "live" || !sensor.current?.micOk) {
      discard();
      return go({ name: "home" });
    }
    if (question) endAnswer();
    setPhase("saving");
    if (s.sendFrames && frames.current.length < 4) {
      const f = sensor.current.grabFrame();
      if (f) frames.current.push(f);
    }
    const sn = sensor.current;
    const summary = sn.stop(qaRanges.current);
    sensor.current = null;
    releaseWake();
    if (!summary.micAvailable) return go({ name: "home" });
    const transcript = sn.transcript();
    const id = `s${Date.now().toString(36)}`;
    const rec: SessionRecord = {
      id,
      startedAt: new Date(Date.now() - summary.durationSec * 1000).toISOString(),
      date: today,
      talkId,
      personaId,
      missionId: mission?.id,
      isComebackMission: mission?.id === COMEBACK_MISSION.id,
      summary,
      findings: ruleFindings(summary, qa.current),
      axes: axisScores(summary, qa.current),
      timeline: [...timeline.current, ...sn.timeline].sort((a, b) => a.t - b.t),
      transcript,
      qa: qa.current,
    };
    if (mission) rec.missionMet = missionMet(mission, rec);
    sessionStorage.setItem(`frames:${id}`, JSON.stringify(frames.current)); // 탭을 닫으면 사라진다
    update((d) => {
      const before = d.sessions.filter((x) => x.date === today);
      const days = practiceDays([...d.sessions, rec]);
      const g = applySession(d.habit, { session: rec, sessionsToday: before, streakAfter: currentStreak(days, today), recent: d.sessions }, today);
      rec.affinityGained = g.gained;
      return {
        ...d,
        habit: g.state,
        sessions: [...d.sessions, rec],
        openingMemory: opening ? { kind: opening, sessionId: id } : undefined,
        flags: { ...d.flags, [`levelup:${id}`]: g.leveledUp, [`unlocks:${id}`]: g.newUnlocks.length > 0, "talk:last-free": talkId === "free" },
        eventQueue: d.eventQueue,
      };
    });
    // 영상: 기기(IndexedDB)에만 저장 · 서버로는 기록 화면에서 '보내기' 를 눌러야 간다
    void sn.video().then(async (blob) => {
      if (!blob) return;
      try {
        const r = await saveVideo(id, blob);
        if (r.saved)
          update((d) => ({ ...d, sessions: d.sessions.map((x) => (x.id === id ? { ...x, video: { key: id, bytes: blob.size, mime: blob.type } } : r.evicted.includes(x.id) ? { ...x, video: undefined } : x)) }));
      } catch {
        /* 저장 못 함 (IndexedDB 막힘) — 측정 기록은 그대로 */
      }
    });
    go({ name: "report", id, fresh: true });
  };

  if (phase === "setup")
    return (
      <>
        <header className="top">
          <button className="btn ghost" onClick={() => go({ name: "home" })}>
            닫기
          </button>
          <h1>연습 준비</h1>
          <span />
        </header>
        {mission && (
          <section className="card mission">
            <h2>{mission.title}</h2>
            <p className="meta">오늘의 미션</p>
            <p>{mission.how}</p>
          </section>
        )}
        <section className="card">
          <h2>들어 줄 사람</h2>
          <div className="seg">
            {PERSONAS.map((p) => (
              <button key={p.id} className={p.id === personaId ? "on" : ""} aria-pressed={p.id === personaId} onClick={() => setPersonaId(p.id)}>
                {p.name}
              </button>
            ))}
          </div>
          <p className="muted small">{persona.role}. {persona.style}</p>
        </section>
        <section className="card">
          <h2>발표</h2>
          <div className="seg">
            {BUILTIN_TALKS.map((t) => (
              <button key={t.id} className={t.id === talkId ? "on" : ""} aria-pressed={t.id === talkId} onClick={() => setTalkId(t.id)}>
                {t.id === "free" ? "자유 연습" : "2026-08 세미나"}
              </button>
            ))}
          </div>
          <p className="muted small">{talk.note}</p>
          <label className="field">
            <span>내 핵심어 (쉼표로)</span>
            <input value={ownKw} onChange={(e) => setOwnKw(e.target.value)} placeholder="예: 계면, 산화, 4.25 V" />
          </label>
          <div className="opening-cue">
            {!s.mascotHidden && <Mascot outfit={s.mascotOutfit} emotion={cue.emotion} size={80} reduced={reduced} />}
            <p aria-live="polite">{cue.text}</p>
          </div>
          <div className="seg" role="group" aria-label="첫 문장 방식">
            {(["question", "conclusion"] as const).map((kind) => (
              <button key={kind} className={opening === kind ? "on" : ""} aria-pressed={opening === kind}
                onClick={() => setOpening(opening === kind ? undefined : kind)}>
                {kind === "question" ? "질문부터" : "결론부터"}
              </button>
            ))}
          </div>
          <p className="muted small">선택은 자유예요. 연습을 마치면 고른 방식만 다음 연습까지 이 기기에 기억해요.</p>
        </section>
        <section className="card">
          <label className="switch">
            <input type="checkbox" aria-describedby="camera-use" checked={cam} onChange={(e) => setCam(e.target.checked)} />
            <span>카메라로 얼굴 방향 재기</span>
          </label>
          <p className="muted small" id="camera-use">
            카메라를 켜면 얼굴 방향은 기기에서 분석하고, MediaPipe가 사용량과 성능 통계를 Google에 보내요.
          </p>
          {s.useStt && <p className="muted small">받아쓰기가 켜져 있어요. 브라우저가 음성을 인식 서버로 보낼 수 있어요. 설정에서 끌 수 있어요.</p>}
        </section>
        <button className="btn primary big sticky" onClick={start}>
          시작하기
        </button>
      </>
    );

  if (phase === "failed")
    return (
      <section className="card">
        <h1>측정을 시작할 수 없어요</h1>
        <p role="alert" className="warn-box">{warnings.join(" ")}</p>
        <button className="btn primary big" onClick={start}>다시 시도</button>
        <button className="btn ghost" onClick={finish}>기록 없이 나가기</button>
      </section>
    );

  const hasCamera = sensor.current?.camOk ?? cam;
  const preview = <video ref={video} className={`preview${hasCamera ? "" : " off"}`} hidden={phase === "starting"} playsInline muted aria-hidden="true" />;
  if (phase === "starting")
    return (
      <div className="card">
        {preview}
        <p role="status">마이크를 확인하고 있어요. 아직 기록을 시작하지 않았어요.</p>
        <button className="btn ghost" onClick={finish}>기록 없이 나가기</button>
      </div>
    );

  const t = snap?.t ?? 0;
  const mm = `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
  const paceState = snap?.pace20s == null ? "na" : snap.pace20s > s.paceMax ? "warn" : snap.pace20s < s.paceMin ? "warn" : "ok";

  return (
    <div className="live">
      {preview}
      {!hasCamera && <div className="preview off-note">카메라 꺼짐 · 목소리만 재는 중</div>}
      <div className="live-top">
        <span className="rec" aria-label="녹음 중">
          ● {mm}
        </span>
        <span className="muted">{persona.name} 듣는 중</span>
      </div>
      {(() => {
        const j = liveJudge(snap, { min: s.paceMin, max: s.paceMax });
        const L = (k: string, v: string) => (
          <li className={v} key={k}>
            {k} <b>{v === "ok" ? "좋아요" : v === "warn" ? "살펴요" : "—"}</b>
          </li>
        );
        return <ul className="lamps" aria-label="가벼운 판단">{[L("태도", j.attitude), L("끊김", j.breaks), L("흐름", j.flow)]}</ul>;
      })()}
      <ul className="chips" aria-label="실시간 지표">
        <li className={paceState}>
          속도 <b>{snap?.pace20s == null ? "—" : Math.round(snap.pace20s)}</b>
          <small>음절/분</small>
        </li>
        <li className={snap?.fillersLastMin == null ? "na" : snap.fillersLastMin >= 6 ? "warn" : "ok"}>
          군말 <b>{snap?.fillersLastMin ?? "—"}</b>
          <small>/1분</small>
        </li>
        <li className={snap?.facing == null ? "na" : snap.facing ? "ok" : "warn"}>
          카메라 쪽 <b>{snap?.facing == null ? "—" : snap.facing ? "봄" : "안 봄"}</b>
        </li>
        <li className={snap?.rmsDb == null ? "na" : snap.speaking ? "ok" : ""}>
          소리 <b>{snap?.rmsDb == null ? "—" : snap.speaking ? "말함" : "조용"}</b>
        </li>
      </ul>
      {warnings.length > 0 && (
        <div className="warn-box" role="status">
          {warnings.map((w) => (
            <p key={w}>{w}</p>
          ))}
        </div>
      )}
      {snap?.interim && <p className="interim">{snap.interim}</p>}

      {question && (
        <section className="qcard" role="dialog" aria-label="전문가 질문">
          <h2>{question.q.text}</h2>
          <p className="meta">{persona.name}의 질문</p>
          <p className="muted small">결론 한 문장 → 근거 → 한계. 다 말하면 눌러 주세요.</p>
          <button className="btn primary big" onClick={endAnswer}>
            답변 끝
          </button>
        </section>
      )}

      {!paused && (!s.mascotHidden || (nudge && !question)) && (
        <div className="live-mascot">
          {nudge && !question && <p className="bubble nudge">{nudge.bubbles.join(" ")}</p>}
          {!s.mascotHidden && (
            <Mascot outfit={s.mascotOutfit} emotion={question ? persona.emotion : nudge?.emotion ?? emotion}
              listenLevel={snap?.level ?? 0} size={LIVE_SIZES[s.mascotSize]} reduced={reduced} intensity={0.5} dim={!!question} />
          )}
        </div>
      )}

      {paused && (
        <div className="pause-veil">
          <p>멈췄어요. 화면이 꺼지거나 다른 앱으로 가면 측정이 멈춰요.</p>
          <button
            className="btn primary big"
            onClick={() => {
              sensor.current?.pause(false);
              setPaused(false);
            }}
          >
            이어서 하기
          </button>
        </div>
      )}

      <div className="live-actions">
        <button
          className="btn"
          onClick={() => {
            sensor.current?.pause(!paused);
            setPaused(!paused);
          }}
        >
          {paused ? "이어서" : "멈춤"}
        </button>
        <button className="btn" onClick={askNow} disabled={!!question}>
          질문 받기
        </button>
        <button className="btn primary" onClick={finish} disabled={phase === "saving"}>
          끝내기
        </button>
      </div>
    </div>
  );
}
