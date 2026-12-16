import { useMemo, useState } from "react";
import type { AppApi } from "../App.tsx";
import { practiceDays, addDays } from "../lib/habit.ts";
import { fmt } from "../lib/score.ts";

export default function History({ app }: { app: AppApi }) {
  const { data, go, today, update, events, playEvent } = app;
  const days = useMemo(() => practiceDays(data.sessions), [data.sessions]);
  const [month, setMonth] = useState(today.slice(0, 7));
  const first = new Date(month + "-01T00:00:00");
  const lead = first.getDay();
  const nDays = new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate();
  const cells = [...Array(lead).fill(null), ...Array.from({ length: nDays }, (_, i) => `${month}-${String(i + 1).padStart(2, "0")}`)];
  const shift = (n: number) => {
    const d = new Date(first.getFullYear(), first.getMonth() + n, 1);
    setMonth(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`);
  };
  const recent = data.sessions.slice(-12);
  const seen = events.filter((e) => data.seenEvents[e.id]);

  return (
    <>
      <header className="top">
        <h1>기록</h1>
      </header>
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

      {recent.length > 1 && (
        <section className="card">
          <h2>흐름 (최근 {recent.length}회)</h2>
          <Trend label="속도 (음절/분)" values={recent.map((r) => r.summary.syllablesPerMin)} band={[data.settings.paceMin, data.settings.paceMax]} />
          <Trend label="군말 (분당)" values={recent.map((r) => r.summary.fillersPerMin)} band={[0, 4]} />
          <Trend label="카메라 쪽 (%)" values={recent.map((r) => r.summary.cameraFacingPct)} band={[60, 100]} />
        </section>
      )}

      <section className="plain">
        <h2>연습 목록</h2>
        {data.sessions.length === 0 && <p className="muted">아직 연습이 없어요. 홈에서 미션을 시작해 보세요.</p>}
        <ul className="list">
          {[...data.sessions].reverse().map((r) => (
            <li key={r.id}>
              <button className="link" onClick={() => go({ name: "report", id: r.id })}>
                {r.date} · {Math.round(r.summary.durationSec / 60)}분 · 속도 {fmt(r.summary.syllablesPerMin)} · 질문 {r.qa.length}
              </button>
              <button
                className="btn ghost small"
                aria-label={`${r.date} 기록 지우기`}
                onClick={() => update((d) => ({ ...d, sessions: d.sessions.filter((x) => x.id !== r.id) }))}
              >
                지우기
              </button>
            </li>
          ))}
        </ul>
      </section>

      <section className="plain">
        <h2>추억 앨범</h2>
        {seen.length === 0 ? (
          <p className="muted small">아직 본 이벤트가 없어요.</p>
        ) : (
          <ul className="list">
            {seen.map((e) => (
              <li key={e.id}>
                <button className="link" onClick={() => playEvent(e, true)}>
                  {e.title} · {data.seenEvents[e.id]}
                </button>
              </li>
            ))}
          </ul>
        )}
        {data.eventErrors.length > 0 && <p className="warn-box small">이벤트 파일 오류: {data.eventErrors.join(" / ")}</p>}
      </section>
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
