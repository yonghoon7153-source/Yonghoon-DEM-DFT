import type { AppApi } from "../App.tsx";
import { localPrep, pickPrep } from "../lib/loop.ts";

export function todaysPrep({ data, today }: AppApi) {
  const feedback = [...data.sessions].reverse().find(x => x.deep)?.deep ?? null;
  return pickPrep(data.prep ?? null, localPrep({
    today, topic: data.settings.researchTopic, sessions: data.sessions, feedback,
  }), today);
}

export function PrepNotes({ app, minutes }: { app: AppApi; minutes: number }) {
  const prep = todaysPrep(app);
  return <details className="prep-notes">
    <summary>예상 질문 {prep.questions.length}개와 준비 메모</summary>
    {prep.why && <p className="muted small">{prep.why}</p>}
    <p><strong>전체 {minutes}분 중 요약 연습</strong><br/>{prep.summaryMission}</p>
    <ol className="prep-q">
      {prep.questions.map((q) => <li key={q}>{q}</li>)}
    </ol>
    {prep.recheck && <p className="recheck">{prep.recheck}</p>}
    <p className="muted small">{prep.source === "nightly" ? "오늘을 위해 미리 준비했어요." : "연습을 쌓으면 내 기록에 맞춰 질문이 달라져요."}</p>
    <label className="field"><span>준비 메모 · 이 기기에 자동 저장</span>
      <textarea rows={3} maxLength={1200} placeholder="답변에 넣을 근거를 적어 보세요"
        value={app.data.prepMemo ?? ""} onChange={e=>{
          const prepMemo = e.target.value;
          app.update(d => ({...d, prepMemo}));
        }}/>
    </label>
  </details>;
}
