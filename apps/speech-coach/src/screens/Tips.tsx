import { useEffect } from "react";
import { AXIS_LABEL, CRITIQUES, TIPS, type Axis } from "../data/kb.ts";

export default function Tips({ focus }: { focus?: string }) {
  useEffect(() => {
    if (focus) document.getElementById(`c-${focus}`)?.scrollIntoView({ block: "start" });
  }, [focus]);
  return (
    <>
      <header className="top">
        <h1>팁북</h1>
      </header>
      <section className="plain">
        <h2>발표 팁</h2>
        <ul className="tips grid">
          {TIPS.map((t) => (
            <li key={t.title}>
              <b>{t.title}</b>
              <p className="small">{t.body}</p>
            </li>
          ))}
        </ul>
      </section>
      {(["delivery", "nonverbal", "content", "qa"] as Axis[]).map((ax) => (
        <section className="plain" key={ax}>
          <h2>{AXIS_LABEL[ax]}에서 듣는 지적</h2>
          {CRITIQUES.filter((c) => c.axis === ax).map((c) => (
            <details key={c.id} id={`c-${c.id}`} open={focus === c.id}>
              <summary>
                {c.title} {c.auto ? <small className="tag">앱이 잼</small> : <small className="tag soft">사람이 봄</small>}
              </summary>
              <p className="quote">“{c.heard}”</p>
              <p className="small">{c.why}</p>
              <ul className="small">
                {c.fix.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
              {c.measures && <p className="muted small">앱이 실제로 재는 것: {c.measures}</p>}
              {c.threshold && (
                <p className="muted small">
                  문턱: {c.threshold.goodMin ?? "—"} – {c.threshold.goodMax ?? "—"} {c.threshold.unit}
                </p>
              )}
              <p className="muted small">출처: {c.source}</p>
            </details>
          ))}
        </section>
      ))}
    </>
  );
}
