import { dialogueEnded } from "../mascot/smile.ts";
import { wardrobeFor } from "../lib/wardrobe.ts";
import { LiveVisual } from "../components/VisualReport.tsx";
import RecordingPlayer from "../components/RecordingPlayer.tsx";
import { speechOptions } from "../lib/relationship.ts";
import { bridgeBase, hasBridge } from "../lib/deployment.ts";
// 리포트 — 용순이 반응(칭찬은 실제 값 · 지적은 말투만 단계별) · 축별 점수(총점 없음) · 지적 → 팁북 · 질문 답변 · 심층 리뷰.

import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { AppApi } from "../App.tsx";
import Mascot from "../components/Mascot.tsx";
import { MemoryNotice } from "../components/MemoryAlbum.tsx";
import Bubbles from "../components/Bubbles.tsx";
import { spokenMetric } from "../lib/spokenFeedback.ts";
import { unlockAudio } from "../lib/voice.ts";
import { ReportFiles } from "../components/DrivePanel.tsx";
import { useVoiceLine } from "../components/useVoiceLine.ts";
import { dialogueTurn, joinLines, say, speaksCasually, contextVars, type Utterance } from "../lib/dialogue.ts";
import { AXIS_LABEL, critiqueById } from "../data/kb.ts";
import { fmt, itemScore, itemValues, missingLabel } from "../lib/score.ts";
import { MISSIONS, COMEBACK_MISSION, shortNote, speechBlend, stageFor, temperature, practiceDays } from "../lib/habit.ts";
import { pickEvents } from "../lib/events.ts";
import { GENERAL } from "../data/talks.ts";
import { personaById } from "../data/personas.ts";
import type { ExpertReview, SessionRecord } from "../lib/types.ts";

function reaction(rec: SessionRecord, prev: SessionRecord[], ctx: Parameters<typeof say>[1], leveled: boolean): Utterance | null {
  ctx = dialogueTurn(ctx);
  const casual = speaksCasually(ctx);
  const vals = itemValues(rec.summary, rec.qa);
  const parts: Utterance[] = [];
  const mission = [...MISSIONS, COMEBACK_MISSION].find((m) => m.id === rec.missionId);
  const metric = (id: string, v: number) => spokenMetric(id, v, casual, rec.summary.paceGoal) ??
    { title: critiqueById(id)?.title ?? id, value: fmt(v), unit: critiqueById(id)?.threshold?.unit ?? "", fix: critiqueById(id)?.fix[0] ?? "" };
  // 칭찬 — 근거가 있는 값으로만
  let praised = false;
  if (rec.isComebackMission) {
    const u = say("comeback_done", ctx);
    if (u) parts.push(u);
    praised = true;
  }
  if (!praised && mission && mission.id !== "m-comeback") {
    const id = mission.critique;
    const v = vals[id];
    const last = [...prev].reverse().find((p) => itemValues(p.summary, p.qa)[id] != null);
    const lv = last ? itemValues(last.summary, last.qa)[id] : null;
    if (v != null && lv != null && (itemScore(id, v, rec.summary.paceGoal) ?? 0) > (itemScore(id, lv, last!.summary.paceGoal) ?? 0)) {
      const u = say("praise_improved", { ...ctx, vars: { ...ctx.vars, ...metric(id, v), before: metric(id, lv).value } });
      if (u) parts.push(u);
      praised = true;
    } else if (rec.missionMet && v != null) {
      const u = say("praise_met", { ...ctx, vars: { ...ctx.vars, ...metric(id, v) } });
      if (u) parts.push(u);
      praised = true;
    }
  }
  const top = rec.findings.find((f) => f.value !== null && critiqueById(f.id)?.threshold);
  if (!praised) {
    const u = say("praise_effort", { ...ctx, hasAdvice: !!top });
    if (u) parts.push(u);
  }
  if (top?.value != null) {
    const u = say("critique", {
      ...ctx,
      metricAlreadySpoken: praised && !rec.isComebackMission && mission?.critique === top.id,
      vars: { ...ctx.vars, ...metric(top.id, top.value) },
    });
    if (u) parts.push(u);
  }
  if (leveled) {
    const u = say("levelup", { ...ctx, after: "feedback" });
    if (u) parts.push(u);
  }
  if (!parts.length) return null;
  return joinLines(parts);
}

import { relatedTips, speechCopy, speechOpen, unavailable } from "../lib/coachingChoice.ts";
import { keepText } from "../lib/keepRecords.ts";

export default function Report({ app, id, fresh }: { app: AppApi; id: string; fresh: boolean }) {
  const { data, update, go, today, reduced, events, playEvent, eventContext } = app;
  const idx = data.sessions.findIndex((x) => x.id === id);
  const rec = data.sessions[idx];
  const s = rec?.measurement?.localOnly
    ? {...data.settings,voiceOn:false} : data.settings;
  const stage = stageFor(data.habit.affinity);
  const leveled = !!data.flags[`levelup:${id}`] && fresh;
  const [talking, setTalking] = useState(false);
  const [review, setReview] = useState<{ state: "idle" | "preview" | "busy" | "done" | "error"; msg?: string }>({ state: rec?.review ? "done" : "idle" });

  const utt = useMemo(
    () =>
      rec
        ? reaction(rec, data.sessions.slice(0, idx), { stage: stage.level, blendPrev: speechBlend(data.habit.affinity), temperature: temperature(practiceDays(data.sessions,data.manualLog), today), name: s.name, ...speechOptions(data), recent: data.recentLines, vars: contextVars({ topic: s.researchTopic, talkDate: s.talkDate, today, lastIssue: s.rememberPractice === false ? undefined : critiqueById(data.sessions[idx - 1]?.findings[0]?.id ?? "")?.title }) }, leveled)
        : null,
    [id], // eslint-disable-line react-hooks/exhaustive-deps
  );

  const v = useVoiceLine(s);
  const shownFor = useRef<string | null>(null);
  useLayoutEffect(() => {
    if (!fresh || !utt) return;
    v.playLines(utt.lines, stage.level);
    update(d=>d.recentLines[d.recentLines.length-1]===utt.key ? d : {...d,recentLines:[...d.recentLines,utt.key].slice(-5)});
  }, [id]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!fresh || !rec || rec.measurement?.localOnly || v.pending || v.speaking || shownFor.current === id || !events.length) return;
    const { show } = pickEvents(events, eventContext("report", { newStageReached: leveled ? stage.level : null }));
    if (!show) return;
    const timer = window.setTimeout(() => {
      shownFor.current = id;
      playEvent(show, false, id);
    }, 1200);
    return () => clearTimeout(timer);
  }, [id, fresh, rec, events, eventContext, leveled, stage.level, playEvent, v.speaking, v.pending]);

  if (!rec) return <p className="card">기록을 찾을 수 없어요.</p>;
  const original = personaById(rec.personaId);
  const short = shortNote(rec.summary.durationSec, practiceDays(data.sessions, data.manualLog).has(rec.date));
  const persona = rec.difficulty && rec.talkId!=="research" ? {...original,...GENERAL[original.id],style:""} : original;
  let frames: string[] = [];
  try { frames = JSON.parse(sessionStorage.getItem(`frames:${id}`) ?? "[]"); } catch { /* 사설 모드 */ }

  const sendReview = async () => {
    setReview({ state: "busy" });
    try {
      const res = await fetch(`${bridgeBase(s.bridgeUrl)}/api/review`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          engine: s.engine,
          persona: { name: persona.name, role: persona.role, style: persona.style },
          summary: rec.summary,
          findings: rec.findings,
          transcript: rec.transcript.slice(0, 12000),
          qa: rec.qa,
          frames: s.sendFrames ? frames : [],
        }),
      });
      if (!res.ok) throw new Error(`${res.status} ${await res.text()}`.slice(0, 200));
      const r: ExpertReview = await res.json();
      update((d) => ({ ...d, sessions: d.sessions.map((x) => (x.id === id ? { ...x, review: r } : x)) }));
      setReview({ state: "done" });
    } catch (e) {
      setReview({ state: "error", msg: `PC 리뷰 서버에 닿지 못했어요 (${(e as Error).message}). 아래 규칙 기반 결과는 그대로 쓸 수 있어요.` });
    }
  };

  return (
    <>
      <header className="top">
        <button className="btn ghost" onClick={() => go({ name: "history" })}>
          기록
        </button>
        <h1>연습 결과</h1>

        <span />
      </header>
      {rec.topic && <p className="small">{rec.topic}</p>}
      <section className="stage compact" aria-label="용순이 반응">
        <div className="stage-cast">
          <Mascot immediateOutfit outfit={wardrobeFor(stage.level, "report")} emotion={v.pending ? "idle" : utt?.faces?.[v.index] ?? utt?.emotion ?? "idle"}
            afterLine={dialogueEnded(v, talking, utt?.lines.length ?? 0)}
            nextEmotion={v.pending ? utt?.emotion : v.speaking ? utt?.faces?.[v.index + 1] : undefined} talking={v.visible === null && talking} voiceLevel={v.voiceLevel} size={140} reduced={reduced} />
          <div className="stage-talk">
            {utt && <Bubbles bubbles={utt.bubbles} speed={reduced || !fresh ? "none" : s.fastTyping ? "fast" : "normal"} onTalking={setTalking} visible={v.visible} onIndex={v.setIndex} />}
            {utt && s.voiceOn && s.voiceVolume > 0 && <button type="button" className="btn small" onClick={() => {
              if (v.pending || v.speaking) v.halt();
              else { unlockAudio(); v.playLines(utt.lines, stage.level); }
            }}>{v.pending ? "준비 중 · 취소" : v.speaking ? "읽기 멈추기" : "피드백 듣기"}</button>}
            {s.voiceOn && s.voiceVolume>0 && (v.unavailable || v.source==="text" || v.source==="browser") &&
              <p className="small" role="status">{v.unavailable || v.source==="text" ? "자막만 표시 · 설정에서 목소리 연결을 확인해 주세요." : "기기 음성으로 재생"}</p>}
          </div>
        </div>
        <div className="action-strip" aria-label="복습">
        <div className="report-row">
          <button className="btn primary report-redo" onClick={() => go({name:"live", missionId:rec.missionId, reprise:{talkId:rec.talkId, topic:rec.topic, difficulty:rec.difficulty, personaId:rec.personaId}})}>다시 연습</button>
        {rec.video && <RecordingPlayer key={rec.video.key} media={rec.video} />}
        </div>
        {rec.recordingNotice && <p className="warn-box small" role="status">{rec.recordingNotice}</p>}
        </div>
        <ul className="rings" aria-label="영역별 점수">
          {rec.axes.map((a) => (
            <li key={a.axis}>
              <Ring value={a.score} />
              <span>{AXIS_LABEL[a.axis]}</span>
            </li>
          ))}
        </ul>
      </section>
      {short && <p className="gain short">{short}</p>}
      {unavailable(rec).length>0 && <section className="card missing-metrics">
        <h2>왜 미측정인가요?</h2>
        {unavailable(rec).map(reason=><p key={reason}>{reason}</p>)}
        {(speechOpen() || !rec.measurement?.camera) && <>
          <p>{speechCopy().retry} 설정의 녹화·권한에서 기본값도 바꿀 수 있어요.</p>
          <button className="btn" onClick={()=>go({name:"live",reprise:{personaId:rec.personaId,talkId:rec.talkId,topic:rec.topic,difficulty:rec.difficulty},devices:true})}>다음 연습 측정 선택</button>
        </>}
      </section>}
      <Comparison current={rec} history={data.sessions.slice(0,idx)} />

          {relatedTips(rec).map(tip=>
            <button key={tip.ref} className="link" onClick={()=>go({name:"tips",focus:tip.ref})}>관련 팁 · {tip.text}</button>)}

      {fresh && (rec.affinityGained ?? 0) > 0 && (
        <p className="gain">
          사이 +{rec.affinityGained}
          {leveled && ` · ‘${stage.name}’ 단계에 왔어요`}
        </p>
      )}

      <MemoryNotice app={app} onOpen={v.halt} />
      <section className="card report-actions" aria-label="복습">
        <p className="muted small">
          {Math.floor(rec.summary.durationSec / 60)}분 {rec.summary.durationSec % 60}초 · 말한 시간 {rec.summary.micAvailable && rec.summary.volumeAvailable !== false ? `${rec.summary.speakingSec}초` : "못 잼"} · 받아쓰기 {rec.summary.sttAvailable ? "됨" : "안 됨"} · 카메라 {rec.summary.camAvailable ? "됨" : "안 됨"}
        </p>
        <ReportFiles rec={rec} />
        {fresh && data.keep?.record === id && <p className="small" role="status">{keepText(data.keep.kept).title}.{" "}
          <button type="button" className="link" onClick={() => go({ name: "history", keep: true })}>기록 지키기</button></p>}
      </section>
      {rec.findings.length > 0 && (
        <section className="card">
          <h2>고칠 점</h2>
          <ul className="findings">
            {rec.findings.slice(0, 5).map((f, k) => {
              const c = critiqueById(f.id);
              return (
                <li key={k}>
                  <span className={`sev ${f.severity}`}>{f.severity}</span>
                  <div>
                    <p>{f.note}</p>
                    {c && <p className="muted small">{c.fix[0]}</p>}
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      )}
      <details className="card score-sheet">
        <summary>무엇을 쟀나 · 항목별 점수</summary>
        <p className="muted small">총점은 내지 않아요. 항목마다 권장 범위에 들면 100이고, 못 잰 항목은 빼요.</p>
        {rec.axes.map((a) => (
          <div key={a.axis} className="axis">
            <div className="row between">
              <h3>{AXIS_LABEL[a.axis]}</h3>
              <b>{a.score ?? "못 잼"}</b>
            </div>
            <table>
              <tbody>
                {(a.items ?? []).map((it) => {
                  const c = critiqueById(it.id);
                  if (!c) return <tr key={it.id}><th scope="row">이전 측정 항목</th><td>{fmt(it.value)}</td><td>{it.score ?? "—"}</td></tr>;
                  return (
                    <tr key={it.id}>
                      <th scope="row">
                        <button className="link" onClick={() => go({ name: "tips", focus: it.id })}>
                          {c.title}
                        </button>
                      </th>
                      <td>
                        {it.value == null ? missingLabel(rec.summary, it.id) : fmt(it.value)} <small>{it.value != null ? c.threshold?.unit : ""}</small>
                      </td>
                      <td className={it.score == null ? "na" : it.score >= 100 ? "ok" : it.score >= 60 ? "mid" : "bad"}>{it.score ?? "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ))}
      </details>
      <LiveVisual app={app} rec={rec} key={rec.id} />
      {rec.qa.length > 0 && (
        <section className="plain">
          <h2>질문과 답</h2>
          {rec.qa.map((q, k) => (
            <div key={k} className="qa">
              <p>
                <b>{q.question}</b>
              </p>
              <p className="muted small">
                {q.durationSec}초 · 첫 5초 군말 {q.fillersFirst5s == null ? "못 잼" : `${q.fillersFirst5s}번`}
              </p>
              {q.transcript && <p className="small">{q.transcript.slice(0, 240)}</p>}
            </div>
          ))}
        </section>
      )}

      <section className="card">
        <h2>{persona.name}의 심층 리뷰</h2>
        {rec.review ? (
          <ReviewView r={rec.review} />
        ) : !hasBridge(s.bridgeUrl) ? (
          <p className="muted small">기기에서 분석한 결과는 그대로 볼 수 있어요. 심층 리뷰는 설정에서 PC 리뷰 서버를 연결하면 쓸 수 있어요.</p>
        ) : s.engine === "off" ? (
          <p className="muted small">설정에서 리뷰 엔진(Codex · Claude · 모의)을 고르면 받을 수 있어요.</p>
        ) : review.state === "preview" ? (
          <>
            <p className="small">보내는 것: 위 지표 숫자 · 받아쓰기 {rec.transcript.length}자 · 질문과 답 {rec.qa.length}개 · 사진 {s.sendFrames ? `${frames.length}장` : "없음"}.</p>
            <p className="muted small">원본 영상·음성은 보내지 않아요. PC 리뷰 서버는 응답 뒤 임시 파일을 지워요.</p>
            <div className="row">
              <button className="btn primary" onClick={sendReview}>
                보내기
              </button>
              <button className="btn ghost" onClick={() => setReview({ state: "idle" })}>
                취소
              </button>
            </div>
          </>
        ) : (
          <>
            {review.state === "error" && <p className="warn-box">{review.msg}</p>}
            <button className="btn" disabled={review.state === "busy"} onClick={() => setReview({ state: "preview" })}>
              {review.state === "busy" ? "듣는 중…" : "심층 리뷰 받기"}
            </button>
          </>
        )}
      </section>

      <section className="plain">
        <h2>오늘 질문이 그 분야 사람다웠나요?</h2>
        <input
          type="range"
          min={0}
          max={10}
          value={rec.selfRating ?? 5}
          aria-label="질문 현실감 0에서 10"
          onChange={(e) => {
            const v = +e.target.value;
            update((d) => ({ ...d, sessions: d.sessions.map((x) => (x.id === id ? { ...x, selfRating: v } : x)) }));
          }}
        />
        <p className="muted small">{rec.selfRating ?? "—"} / 10 · 이 값이 이 앱의 첫째 성공 기준이에요.</p>
      </section>
      <button className="btn primary big" onClick={() => go({ name: "home" })}>
        홈으로
      </button>
    </>
  );
}

function ReviewView({ r }: { r: ExpertReview }) {
  return (
    <div className="review">
      <p>{r.summary}</p>
      {r.strengths.length > 0 && (
        <>
          <h3>좋았던 점</h3>
          <ul>
            {r.strengths.map((x, i) => (
              <li key={i}>{x}</li>
            ))}
          </ul>
        </>
      )}
      <h3>지적</h3>
      <ul className="findings">
        {r.issues.map((x, i) => (
          <li key={i}>
            <span className={`sev ${x.severity}`}>{x.severity}</span>
            <div>
              <p>
                <b>{x.title}</b> — {x.evidence}
              </p>
              <p className="muted small">{x.fix}</p>
            </div>
          </li>
        ))}
      </ul>
      {r.expected_questions.length > 0 && (
        <>
          <h3>나올 법한 질문</h3>
          <ul>
            {r.expected_questions.map((x, i) => (
              <li key={i}>{x}</li>
            ))}
          </ul>
        </>
      )}
      <p className="small">
        <b>다음 목표</b> {r.next_goal}
      </p>
      {r.could_not_check.length > 0 && <p className="muted small">확인 못 한 것: {r.could_not_check.join(" · ")}</p>}
      <p className="muted small">엔진: {r.engine}</p>
    </div>
  );
}

/** 영역 점수 링 (총점은 내지 않는다 — 영역마다 하나) */
function Ring({ value }: { value: number | null }) {
  const r = 22;
  const c = 2 * Math.PI * r;
  const v = value ?? 0;
  const tone = value == null ? "na" : v >= 100 ? "ok" : v >= 60 ? "mid" : "bad";
  return (
    <svg className={`ring ${tone}`} viewBox="0 0 56 56" width="56" height="56" role="img" aria-label={value == null ? "못 잼" : `${value}점`}>
      <circle cx="28" cy="28" r={r} className="ring-track" />
      <circle cx="28" cy="28" r={r} className="ring-fill" strokeDasharray={`${(c * v) / 100} ${c}`} transform="rotate(-90 28 28)" />
      <text x="28" y="33" textAnchor="middle">{value ?? "—"}</text>
    </svg>
  );
}

const compareRows=[
  ["syllablesPerMin","발화 속도","음절/분"],
  ["fillersPerMin","군말","회/분"],
  ["keywordHitPct","핵심어 포함률","%"],
  ["durationSec","발표 시간","초"],
] as const;

function Comparison({current,history}:{current:SessionRecord;history:SessionRecord[]}){
  const title=current.topic?.trim();
  const previous=title ? history.slice().reverse().find(r=>r.topic?.trim()===title) : undefined;
  return <section className="card compare">
    <h2>지난 연습과 비교</h2>
    <p className="small">{previous ? previous.date+"에 같은 주제로 연습했어요." :
      title ? "다시 연습하면 같은 주제의 두 기록을 비교할 수 있어요." : "다음에는 주제를 입력해 두세요. 같은 제목의 이전 기록을 찾을 수 있어요."}</p>
    {current.summary.uncertain && <p role="status">받아쓰기가 정확했나요? 인식 신뢰도가 낮거나 확인되지 않아 발화 지표는 미측정으로 남겼어요.</p>}
    <table aria-label="같은 주제의 연습 비교">
      <thead><tr><th scope="col">항목</th><th scope="col">이전</th><th scope="col">이번</th><th scope="col">차이</th></tr></thead>
      <tbody>{compareRows.map(([key,label,unit])=>{
        const a=previous?.summary[key],b=current.summary[key];
        const diff=a==null||b==null?null:Math.round((b-a)*10)/10;
        const rate=key==="syllablesPerMin"||key==="fillersPerMin";
        const blank=(r:SessionRecord)=>rate&&missingLabel(r.summary)!=="못 잼"?"측정 부족":"미측정";
        return <tr key={key}><th scope="row">{label}<small>{unit}</small></th>
          <td>{a??(previous?blank(previous):"없음")}</td><td>{b??blank(current)}</td>
          <td>{diff==null?"—":(diff>0?"+":"")+diff+(key==="keywordHitPct"?"%p":"")}</td></tr>
      })}</tbody>
    </table>
    <p className="muted small">속도와 군말은 말한 시간 기준이에요. 핵심어 목록이 다르면 포함률을 직접 비교하기 어려워요. 미측정은 0과 달라요.</p>
  </section>
}
