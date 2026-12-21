import { SampleReport } from "../components/FirstSteps.tsx";
import { VideoLibrary } from "../components/VisualReport.tsx";
import { MemoryAlbum } from "../components/MemoryAlbum.tsx";
import KeepRecords from "../components/KeepRecords.tsx";
import { useMemo, useRef, useState } from "react";
import type { AppApi } from "../App.tsx";
import { OPENING_BEATS } from "../lib/relationship.ts";
import LabIcon from "../components/LabIcon.tsx";
import { currentStreak, stageFor, STAGES, practiceDays, addDays, manualCredit } from "../lib/habit.ts";
import { fmt, missingLabel } from "../lib/score.ts";
import { sendForFeedback } from "../lib/loopSync.ts";
import ReviewDialog from "../components/ReviewDialog.tsx";
import type { SessionRecord } from "../lib/types.ts";
import { bridgeBase, hasBridge } from "../lib/deployment.ts";
import RecordingPlayer from "../components/RecordingPlayer.tsx";
import { cancelSources } from "../lib/drive.ts";
import { deleteVideo, getClips } from "../lib/videoStore.ts";

export default function History({ app, keep }: { app: AppApi; keep?: boolean }) {
  const { data, go, today, update } = app;
  const [fileMsg, setFileMsg] = useState<{id:string; text:string}|null>(null);
  const [sendMsg, setSendMsg] = useState<string | null>(null);
  const [pending,setPending]=useState<{rec:SessionRecord;target:string;files:Blob[]}>();
  const [busy,setBusy]=useState(false);
  const sending=useRef(false);
  async function prepare(rec:SessionRecord){
    if(busy || pending)return;
    setBusy(true);
    setFileMsg(null);
    try{
      const target=bridgeBase(data.settings.bridgeUrl) || location.origin;
      const files=rec.video ? await getClips(rec.video.key) : [];
      if(rec.video && (!files.length || files.reduce((sum,b)=>sum+b.size,0)!==rec.video.bytes))throw Error();
      setPending({rec,target,files});
    }catch{
      setFileMsg({id:rec.id,text:"대상 주소 또는 원본 파일을 확인할 수 없어 보내지 않았어요."});
    }finally{setBusy(false)}
  }
  async function confirmSend(){
    if(!pending || sending.current)return;
    const {rec,target,files}=pending;
    sending.current=true;
    setPending(undefined);
    setBusy(true);
    try{
      const at=await sendForFeedback(target,rec,files);
      update(d=>({...d,sessions:d.sessions.map(x=>x.id===rec.id?{...x,videoSentAt:at}:x)}));
      setFileMsg({id:rec.id,text:"PC 리뷰 서버로 보냈어요."});
    }catch{
      setFileMsg({id:rec.id,text:"전송을 완료하지 못했어요. 다시 보내기 전에 서버에서 일부 자료가 도착했는지 확인하세요."});
    }finally{sending.current=false;setBusy(false)}
  }
  const withMedia = [...data.sessions].reverse().filter((r) => r.video || r.deep || !r.videoSentAt).slice(0, 5);
  const days = useMemo(() => practiceDays(data.sessions,data.manualLog), [data.sessions,data.manualLog]);
  const stage = stageFor(data.habit.affinity);
  const next = STAGES.find(x => x.min > data.habit.affinity);
  const pct = next ? Math.round(100 * (data.habit.affinity-stage.min)/(next.min-stage.min)) : 100;
  const week = Array.from({length:7}, (_,i)=>addDays(today,i-6));
  const [showAll, setShowAll]=useState(false);
  const [month, setMonth] = useState(today.slice(0, 7));
  const first = new Date(month + "-01T00:00:00");
  const lead = first.getDay();
  const nDays = new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate();
  const cells = [...Array(lead).fill(null), ...Array.from({ length: nDays }, (_, i) => `${month}-${String(i + 1).padStart(2, "0")}`)];
  const shift = (n: number) => {
    const d = new Date(first.getFullYear(), first.getMonth() + n, 1);
    setMonth(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`);
  };
  const manual = data.manualLog ?? [];
  const total = data.sessions.length + manual.length;
  const recent = data.sessions.slice(-12);
  const canSend = hasBridge(data.settings.bridgeUrl);

  return (
    <>
      <header className="top">
        <h1>기록</h1>
      </header>
      <section className="card ledger">
        <div className="row between"><h2>최근 연습</h2><span className="ledger-count">전체 {total}회</span></div>
        {total === 0 && <div className="empty">
          <p>수동 연습은 시간과 답변 수가 남고, 측정 연습은 결과 리포트도 볼 수 있어요.</p><SampleReport/>
          <button className="btn primary empty-start" onClick={() => go({ name:"live" })}>첫 연습 준비하기</button>
        </div>}
        {manual.length > 0 && <>
          {data.sessions.length>0 && <p className="small">측정 {data.sessions.length}회 · 수동 {manual.length}회</p>}
          <details open={data.sessions.length === 0}>
            <summary>수동 연습 {manual.length}회</summary>
            <p className="muted small">발표를 측정하지 않아 리포트와 친밀도 점수는 없어요.</p>
            <ul>{[...manual].reverse().map((r,i)=><li key={i}>
              {r.date} · {Math.floor(r.seconds/60)}분 {r.seconds%60}초 · 답변 {r.questions}개
              <p className="muted small">{manualCredit(r.seconds)}</p>
            </li>)}</ul>
          </details>
          {data.sessions.length===0 && <>
            <SampleReport/>
            <button className="btn empty-start" onClick={()=>go({name:"live"})}>측정 연습 준비하기</button>
          </>}
        </>}
        <ul className="list" id="practice-ledger">
          {[...data.sessions].reverse().slice(0,showAll?undefined:3).map((r) => (
            <li key={r.id}>
              <button className="link" onClick={() => go({ name: "report", id: r.id })}>
                <b>{r.topic && r.topic+" · "}{r.date} <span className="link-more">결과 보기 ›</span></b>
                <span className="muted small">{Math.floor(r.summary.durationSec / 60)}분 {Math.round(r.summary.durationSec % 60)}초 · 속도 {r.summary.syllablesPerMin==null ? missingLabel(r.summary) : fmt(r.summary.syllablesPerMin)} · 질문 {r.qa.length}개</span>
              </button>
              {r.video && <RecordingPlayer media={r.video} />}
              <button
                className="btn ghost small"
                aria-label={`${r.date} 기록 지우기`}
                onClick={async () => {
                  if (!confirm("기기에서 이 기록과 녹화·녹음, 대기 중인 전송을 지울까요? Drive 파일은 유지돼요.")) return;
                  try {
                    await cancelSources([r.id], true);
                    if (typeof indexedDB !== "undefined") await deleteVideo(r.video?.key || r.id);
                    try { sessionStorage.removeItem("frames:" + r.id); } catch { /* 세션 저장소가 막힌 경우 */ }
                    update(d => ({ ...d, sessions: d.sessions.filter(x=>x.id!==r.id),
                      openingMemory: d.openingMemory?.sessionId===r.id ? undefined : d.openingMemory }));
                  } catch { setSendMsg("기기 저장소를 확인한 뒤 다시 시도해 주세요."); }
                }}
              >
                지우기
              </button>
            </li>
          ))}
        </ul>
        {data.sessions.length>3&&<button type="button" className="btn small" aria-expanded={showAll} aria-controls="practice-ledger"
          onClick={()=>setShowAll(!showAll)}>{showAll?"최근 3개만 보기":"이전 기록 "+(data.sessions.length-3)+"개 더 보기"}</button>}
        {sendMsg&&<p role="status" className="small">{sendMsg}</p>}
      </section>
      <KeepRecords app={app} saved={total > 0} focus={keep} />
      <details className="card history-panel">
        <summary>영상 파일 분석</summary>
      <VideoLibrary app={app} />
      </details>
      <details className="card history-panel">
        <summary>연습 달력과 친밀도 · 이번 달 {[...days].filter(d=>d.startsWith(month)).length}일</summary>
      <section className="practice-week">
        <h2>최근 7일</h2>
        <p><LabIcon name="streak" size={20}/> 연속 {currentStreak(days,today)}일 · 최고 {data.habit.bestStreak}일</p>
        <ol className="week">
          {week.map(d=><li key={d} className={`${days.has(d)?"done":""}${d===today?" today":""}`}>
            <span>{["일","월","화","수","목","금","토"][new Date(d+"T12:00:00").getDay()]}</span>
            <i role="img" aria-label={d+(days.has(d)?" 연습함":" 연습 안 함")}/>
          </li>)}
        </ol>
        <p><LabIcon name="heart" size={20}/> 용순이와의 사이 · {OPENING_BEATS[stage.level].phase}</p>
        <div className="bar" role="progressbar" aria-label="호감도" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
          <span style={{width:pct+"%"}}/>
        </div>
        <p className="muted small">{next ? `다음 단계 ‘${next.name}’까지 ${next.min-data.habit.affinity}점` : "가장 가까운 사이예요"}</p>
        <p className="muted small">하루 빠져도 괜찮아요. 이틀까지는 아무것도 줄지 않아요.</p>
      </section>
      <section className="card">
        <div className="row between">
          <button className="btn ghost" aria-label="이전 달" onClick={() => shift(-1)}>
            이전
          </button>
          <h2>
            {first.getFullYear()}년 {first.getMonth() + 1}월
          </h2>
          <button className="btn ghost" aria-label="다음 달" onClick={() => shift(1)}>
            다음
          </button>
        </div>
        <div className="cal">
          {["일", "월", "화", "수", "목", "금", "토"].map((w) => (
            <b key={w}>{w}</b>
          ))}
          {cells.map((d, i) => (
            <span key={i} className={d ? `${days.has(d) ? "done" : ""}${d === today ? " today" : ""}` : "blank"}>
              {d ? +d.slice(8) : ""}
            </span>
          ))}
        </div>
        <p className="muted small">
          이번 달 {[...days].filter((d) => d.startsWith(month)).length}일 연습 · 지난 4주 {[...days].filter((d) => d > addDays(today, -28)).length}/28일
        </p>
      </section>
      </details>
      {recent.length > 1 && (
        <section className="card">
          <h2>흐름 (최근 {recent.length}회)</h2>
          <Trend label="속도 (음절/분)" values={recent.map((r) => r.summary.syllablesPerMin)} band={[data.settings.paceMin, data.settings.paceMax]} />
          <Trend label="군말 (분당)" values={recent.map((r) => r.summary.fillersPerMin)} band={[0, 4]} />
          <Trend label="카메라 쪽 (%)" values={recent.map((r) => r.summary.cameraFacingPct)} band={[60, 100]} />
        </section>
      )}

      {pending && <ReviewDialog title={pending.files.length?"원본 파일을 보낼까요?":"연습 내용을 보낼까요?"} cancel={()=>setPending(undefined)}>
        <p>다음날 피드백을 위해 이 PC 리뷰 서버로 전송해요.</p>
        <strong className="target-url">{pending.target}</strong>
        <p>받아쓰기, 지표, 피드백 항목, 질문·답변, 연습 날짜와 발표 유형을 보내요.</p>
        {pending.files.length>0 && <section>
          <h3>원본 {pending.files.length}개 · {pending.rec.video!.bytes.toLocaleString("ko-KR")}바이트</h3>
          <p>{pending.files.every(f=>f.type.startsWith("audio/"))
            ? "녹음 파일이라 얼굴 영상은 없고 목소리가 포함될 수 있어요."
            : "얼굴·주변 모습과 본인 또는 다른 사람의 목소리가 포함될 수 있어요."}</p>
          <p>서버로 보낸 사본은 이 기기에서 삭제해도 남을 수 있어요.</p>
        </section>}
        <button className="btn danger" onClick={confirmSend}>{pending.files.length?"원본 포함 전송":"연습 내용 전송"}</button>
      </ReviewDialog>}
      <details className="card history-panel">
        <summary>다음날 피드백 · 파일 관리</summary>
      <section className="card">
        <h2>다음날 피드백</h2>
        <p className="muted small">{canSend
          ? "‘피드백 받기’에서 전송할 내용과 서버를 먼저 확인하세요. Codex는 받아쓰기와 지표를 바탕으로 다음날 피드백을 준비해요."
          : "녹화는 이 기기에 저장돼요. 다음날 피드백은 설정에서 PC 리뷰 서버를 연결하면 요청할 수 있어요."}</p>

        <ul className="list">
          {withMedia.map((r) => (
            <li key={r.id} className="fb">
              <div>
                <b>{r.topic && r.topic+" · "}{r.date}</b> <span className="muted small">{r.video ? `${r.video.mime.startsWith("audio/") ? "녹음" : "녹화"} ${(r.video.bytes / 1048576).toFixed(1)} MB` : "저장 파일 없음"}{r.videoSentAt ? " · 보냄" : ""}</span>
                {r.deep ? (
                  <div className="deep">
                    {r.deep.content.length > 0 && <p><span className="tag">내용</span> {r.deep.content[0]}</p>}
                    {r.deep.script.length > 0 && <p><span className="tag">대본</span> {r.deep.script[0]}</p>}
                    {r.deep.attitude.length > 0 && <p><span className="tag">태도</span> {r.deep.attitude[0]}</p>}
                    <p className="muted small">{r.deep.engine} · {r.deep.scope}</p>
                  </div>
                ) : (
                  !r.videoSentAt && <p className="muted small">아직 피드백 없음</p>
                )}
              </div>
              <div className="row">
                {canSend && !r.videoSentAt && (
                  <button
                    className="btn small"
                    disabled={busy}
                    onClick={()=>void prepare(r)}
                  >
                    피드백 받기
                  </button>
                )}
                {r.video && (
                  <button
                    className="btn ghost small"
                    onClick={async () => {
                      if (!r.video) return;
                      try {
                        await cancelSources([r.video.key]);
                        await deleteVideo(r.video.key);
                        update((d) => ({
                          ...d,
                          sessions: d.sessions.map((x) => x.id === r.id ? { ...x, video: undefined, recordingNotice: undefined } : x),
                        }));
                      } catch { setFileMsg({id:r.id,text:"파일을 지우지 못했어요. 저장소 권한을 확인해 주세요."}); }
                    }}
                  >
                    파일 지우기
                  </button>
                )}
              </div>
              {fileMsg?.id===r.id&&<p role="status" className="small">{fileMsg.text}</p>}
            </li>
          ))}
        </ul>
      </section>
      </details>
      <MemoryAlbum app={app} />
    </>
  );
}

function Trend({ label, values, band }: { label: string; values: (number | null)[]; band: [number, number] }) {
  const xs = values.map((v, i) => [i, v] as const).filter(([, v]) => v !== null) as [number, number][];
  if (xs.length < 2) return <p className="muted small">{label}: 잰 값이 부족해요</p>;
  const all = [...xs.map(([, v]) => v), ...band];
  const lo = Math.min(...all);
  const hi = Math.max(...all);
  const W = 300;
  const H = 64;
  const y = (v: number) => H - 6 - ((v - lo) / (hi - lo || 1)) * (H - 12);
  const x = (i: number) => 6 + (i / Math.max(1, values.length - 1)) * (W - 12);
  return (
    <figure className="trend">
      <figcaption className="small">
        {label} · 마지막 {fmt(xs[xs.length - 1][1])}
      </figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" height={H} role="img" aria-label={label}>
        <rect x="0" y={y(band[1])} width={W} height={Math.max(2, y(band[0]) - y(band[1]))} className="trend-band" />
        <polyline points={xs.map(([i, v]) => `${x(i)},${y(v)}`).join(" ")} className="trend-line" fill="none" strokeWidth="2.4" />
        {xs.map(([i, v]) => (
          <circle key={i} cx={x(i)} cy={y(v)} r="3.4" className="trend-dot" />
        ))}
      </svg>
    </figure>
  );
}
