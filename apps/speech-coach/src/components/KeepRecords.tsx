import { useEffect, useRef, useState } from "react";
import type { AppApi } from "../App.tsx";
import { BACKUP, installGuide, isApp, isKept, keepText, saveBackup } from "../lib/keepRecords.ts";
import ReviewDialog from "./ReviewDialog.tsx";

/** 기록 탭의 '기록 지키기'. 브라우저가 기록을 지켜 주는지, 내보내기, 홈 화면 앱 안내를 한 곳에 둔다. */
export default function KeepRecords({ app, saved, focus }: { app: AppApi; saved: boolean; focus?: boolean }) {
  const { data } = app;
  const [kept, setKept] = useState(data.keep?.kept === true);
  const [asking, setAsking] = useState(false);
  const [note, setNote] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const guide = isApp() ? null : installGuide();
  useEffect(() => {
    // 지난 답이 아니라 지금 브라우저가 말하는 상태를 보여 준다. 이 확인은 창을 띄우지 않는다.
    let here = true;
    void isKept().then((now) => { if (here) setKept(now); });
    return () => { here = false; };
  }, [data.keep]);
  useEffect(() => {
    // 화면 전체가 아니라 본문만 움직인다. scrollIntoView 는 아래 메뉴 줄까지 밀어 올릴 수 있다.
    const card = heading.current?.parentElement, main = card?.closest("main");
    if (!focus || !card || !main) return;
    main.scrollTop += card.getBoundingClientRect().top - main.getBoundingClientRect().top - 8;
    heading.current?.focus({ preventScroll: true });
  }, [focus]);

  if (!saved && !guide) return null;
  const text = keepText(kept, { asked: !!data.keep });
  return (
    <section className="card keep-records" aria-labelledby="keep-title">
      <h2 id="keep-title" ref={heading} tabIndex={-1}>기록 지키기</h2>
      {saved && <>
        <p><b>{text.title}.</b> {text.body}</p>
        <button type="button" className="btn small" onClick={() => setAsking(true)}>{BACKUP.button}</button>
        {note && <p role="status" className="small">{note}</p>}
      </>}
      {guide && <details>
        <summary>홈 화면에 앱으로 두기</summary>
        <p className="small">{guide.why}</p>
        <ol className="small">{guide.steps.map((step) => <li key={step}>{step}</li>)}</ol>
        {guide.notes.map((line) => <p key={line} className="small">{line}</p>)}
      </details>}
      {asking && <ReviewDialog title={BACKUP.title} cancel={() => setAsking(false)}>
        <p>{BACKUP.detail}</p>
        <button type="button" className="btn primary" onClick={() => {
          setAsking(false);
          void saveBackup(data).then((how) => setNote(how === "cancelled" ? "내보내지 않았어요." : `‘${BACKUP.name}’으로 내보냈어요.`));
        }}>{BACKUP.action}</button>
      </ReviewDialog>}
    </section>
  );
}
