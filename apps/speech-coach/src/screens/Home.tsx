import { forHome } from "../lib/wardrobe.ts";
import { OPENING_BEATS, speechOptions } from "../lib/relationship.ts";
import { localPrep, pickPrep } from "../lib/loop.ts";
import { reminderDue } from "../lib/reminder.ts";
import { useEffect, useLayoutEffect, useMemo, useState } from "react";
import type { AppApi } from "../App.tsx";
import Mascot from "../components/Mascot.tsx";
import { MemoryNotice } from "../components/MemoryAlbum.tsx";
import Bubbles from "../components/Bubbles.tsx";
import { dialogueTurn, joinLines, say, greetSituation, contextVars, type Utterance } from "../lib/dialogue.ts";
import { critiqueById } from "../data/kb.ts";
import { useVoiceLine } from "../components/useVoiceLine.ts";
import LabIcon from "../components/LabIcon.tsx";
import { audioUnlocked, unlockAudio } from "../lib/voice.ts";
import { addDays, speechBlend, currentStreak, daysSinceLast, pickMission, practiceDays, stageFor, STAGES, temperature } from "../lib/habit.ts";

const WD = ["일", "월", "화", "수", "목", "금", "토"];

export default function Home({ app }: { app: AppApi }) {
  const { data, today, update, go, reduced } = app;
  const s = data.settings;
  const days = useMemo(() => practiceDays(data.sessions), [data.sessions]);
  const streak = currentStreak(days, today);
  const stage = stageFor(data.habit.affinity);
  const next = STAGES.find((x) => x.min > data.habit.affinity);
  const temp = temperature(days, today);
  const mission = pickMission(data.sessions, today, data.habit.pendingComeback);
  const doneToday = days.has(today);
  const [talking, setTalking] = useState(false);
  const lastDeep = [...data.sessions].reverse().find((x) => x.deep)?.deep ?? null;
  const prep = pickPrep(data.prep ?? null, localPrep({ today, topic: s.researchTopic, sessions: data.sessions, feedback: lastDeep }), today);

  const [utt] = useState<Utterance | null>(() => {
    const away = daysSinceLast(data.habit, today);
    const firstToday = data.lastGreetDate !== today;
    const drift = stage.level < data.habit.peakLevel && (away ?? 0) <= 1; // 식은 뒤 돌아와 연습 중 — 서운함만
    const rem = reminderDue({ now: new Date(), today, on: s.remindOn, hour: s.remindHour, practicedToday: doneToday, lastPracticeDate: data.habit.lastPracticeDate, lastRemindDate: data.lastRemindDate ?? null });
    // 저녁에 아직 안 했으면 리마인더 대사가 인사를 대신한다 (앱 안 배너 = 무대 말풍선)
    const sit = data.habit.pendingComeback ? "comeback_intro" : rem.due && data.sessions.length ? rem.situation : firstToday ? (drift ? "greet_drift" : greetSituation(data.sessions.length ? away : null)) : "mission_intro";
    const ctx = dialogueTurn({ stage: stage.level, blendPrev: speechBlend(data.habit.affinity), temperature: temp, name: s.name, ...speechOptions(data), recent: data.recentLines, vars: { ...contextVars({ topic: s.researchTopic.trim() ? prep.topic || s.researchTopic : undefined, talkDate: s.talkDate, today, lastIssue: s.rememberPractice === false ? undefined : critiqueById(data.sessions[data.sessions.length - 1]?.findings[0]?.id ?? "")?.title }), qn: prep.questions.length || "", mission: mission.title.replace(/^오늘은 /, "").replace(/ 하나만$/, ""), stage: stage.name, streak } });
    const a = say(sit, ctx);
    if (firstToday && a && sit.startsWith("greet_")) {
      const b = say("mission_intro", { ...ctx, missionId: mission.id, after: sit === "greet_first" ? "first" : "greeting" });
      if (b && a.bubbles.length + b.bubbles.length <= 3) return joinLines([a,b]);
    }
    return a;
  });

  const firstGreet = useState(() => data.lastGreetDate !== today)[0];
  const v = useVoiceLine(s);
  useLayoutEffect(() => {
    if (utt && firstGreet) v.playLines(utt.lines, stage.level); // 음성은 그날 첫 인사에만
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!utt) return;
    update((d) => ({ ...d, lastGreetDate: today, recentLines: [...d.recentLines, utt.key].slice(-5), lastRemindDate: utt.key.startsWith("remind_") ? today : d.lastRemindDate }));
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const voiceAction = v.pending || v.speaking ? "읽기 멈추기" : audioUnlocked() ? "다시 듣기" : "목소리 듣기";
  const source = v.unavailable ? "text" : v.source;
  const sourceLabel = source === "recorded" ? "하은 녹음" : source === "browser" ? "기기 음성"
    : source === "text" ? "자막만 표시" : "";
  const week = Array.from({ length: 7 }, (_, i) => addDays(today, i - 6));
  const pct = next ? Math.round(((data.habit.affinity - stage.min) / (next.min - stage.min)) * 100) : 100;

  return (
    <>
      <header className="top">
        <h1><img className="lab-mark" src="icons/icon.svg" width="40" height="40" alt="" />오늘의 연습</h1>
        <button className="icon-btn" aria-label="설정" onClick={() => go({ name: "settings" })}>
          <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
            <path d="M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zm8 3-2 1 .5 2.3-2 2-2.3-.5L13 20h-2l-1.2-2.2-2.3.5-2-2L6 14l-2-2 2-1-.5-2.3 2-2 2.3.5L11 4h2l1.2 2.2 2.3-.5 2 2L18 10z" fill="none" stroke="currentColor" strokeWidth="1.6" />
          </svg>
        </button>
      </header>

      <section className="stage" aria-label="용순이">
        <div className="stage-stats">
          <div className="stat">
            <span className="stat-k"><LabIcon name="heart" size={20} />사이</span>
            <b title={stage.name}>{OPENING_BEATS[stage.level].phase}</b>
            <div className="bar" role="progressbar" aria-label="호감도" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
              <span style={{ width: `${pct}%` }} />
            </div>
          </div>
          <div className="stat">
            <span className="stat-k"><LabIcon name="streak" size={20} />연속</span>
            <b>
              {streak}
              <small>일</small>
            </b>
            <span className="stat-sub">최고 {data.habit.bestStreak}일</span>
          </div>
          <div className="stat">
            <span className="stat-k"><LabIcon name="clock" size={20} />오늘</span>
            <b>{doneToday ? "완료" : `${mission.minutes}분`}</b>
            <span className="stat-sub">{data.habit.pendingComeback ? "복귀 미션" : "미션"}</span>
          </div>
        </div>
        <div className="stage-cast">
          <Mascot entryFront outfit={forHome(stage.level, doneToday)} emotion={v.pending ? "idle" : utt?.faces?.[v.index] ?? utt?.emotion ?? "idle"}
            afterLine={!!utt && v.index === utt.lines.length - 1 && !v.pending && !v.speaking && !talking}
            nextEmotion={v.pending ? utt?.emotion : v.speaking ? utt?.faces?.[v.index + 1] : undefined} talking={v.visible === null && talking} voiceLevel={v.voiceLevel} size={176} reduced={reduced} />
          <div className="stage-talk">
            {utt && <Bubbles bubbles={utt.bubbles} speed={reduced ? "none" : s.fastTyping ? "fast" : "normal"} onTalking={setTalking} visible={v.visible} onIndex={v.setIndex} />}
            {utt && s.voiceOn && s.voiceVolume > 0 && (
              <button
                className="btn chip-btn"
                aria-label={voiceAction}
                aria-describedby={sourceLabel ? "home-voice-source" : undefined}
                onClick={() => {
                  if (v.pending || v.speaking) return v.halt();
                  unlockAudio();
                  v.playLines(utt.lines, stage.level);
                }}
              >
                <LabIcon name="sound" size={19} />
                <span className="voice-action">
                  {voiceAction}
                  <span id="home-voice-source" data-voice-source={sourceLabel ? source : undefined}
                    aria-live="polite">{sourceLabel}</span>
                </span>
              </button>
            )}
          </div>
        </div>
        <p className="stage-next">{next ? `다음 단계 '${next.name}'까지 ${next.min - data.habit.affinity}점` : "가장 가까운 사이예요"}</p>
      </section>

      <MemoryNotice app={app} onOpen={v.halt} />
      <section className="card mission">
        <h2><LabIcon name="mission" size={31} /><span>{mission.title}</span></h2>
        <p>{mission.how}</p>
        <button className="btn primary big" onClick={() => go({ name: "live", missionId: mission.id })}>
          <LabIcon name="play" size={19} /><span>{doneToday ? "한 번 더 하기" : "미션 시작"}</span>
        </button>
        <button className="btn ghost" onClick={() => go({ name: "live" })}>
          자유 연습
        </button>
      </section>

      <section className="card prep" aria-label="오늘 준비">
        <h2><LabIcon name="prep" size={28} /><span>{prep.topic ? `오늘은 ${prep.topic} 설명 어때요` : "오늘 준비"}</span></h2>
        {prep.why && <p className="muted small">{prep.why}</p>}
        <p>{prep.summaryMission}</p>
        <ol className="prep-q">
          {prep.questions.map((q) => (
            <li key={q}>{q}</li>
          ))}
        </ol>
        {prep.recheck && <p className="recheck">{prep.recheck}</p>}
        <p className="muted small">{prep.source === "nightly" ? "어젯밤 PC 에서 준비했어요." : "PC 의 밤 준비가 없어서 이 기기 기록으로 준비했어요."}</p>
      </section>

      <section className="plain">
        <h2><LabIcon name="star" size={27} />이번 주</h2>
        <ol className="week">
          {week.map((d) => (
            <li key={d} className={`${days.has(d) ? "done" : ""}${d === today ? " today" : ""}`}>
              <span>{WD[new Date(d + "T00:00:00").getDay()]}</span>
              <i role="img" aria-label={days.has(d) ? "연습함" : "안 함"} />
            </li>
          ))}
        </ol>
        <p className="muted small">하루 빠져도 괜찮아요. 이틀까지는 아무것도 줄지 않아요.</p>
      </section>
    </>
  );
}
