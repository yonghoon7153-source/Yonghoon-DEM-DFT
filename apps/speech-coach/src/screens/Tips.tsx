import { useEffect, useState } from "react";
import { AXIS_LABEL, CRITIQUES, TIPS, type Axis } from "../data/kb.ts";

export function thresholdText(c:typeof CRITIQUES[number]){
  if(c.id==="C-HOOK")return "첫 1분 안에 결론을 알려 주세요";
  if(!c.threshold)return "";
  const {goodMin:min,goodMax:max,unit}=c.threshold;
  const [count,interval]=unit.split("/");
  const per=interval==="분"?"분당 ":interval==="3분"?"3분당 ":"";
  if(min==null && max===0)return "한 번도 하지 않기";
  if(min==null)return per+max+count+" 이하";
  if(max==null)return per+min+count+" 이상";
  return per+min+count+" 이상 "+max+count+" 이하";
}

export default function Tips({ focus }: { focus?: string }) {
  const [axis, setAxis] = useState<Axis | null>(() => CRITIQUES.find(c=>c.id===focus)?.axis ?? null);
  const [filter, find] = useState("");
  const clean = (s:string)=>s.toLowerCase().replace(/\s+/g,"");
  const query = clean(filter);
  const hints = TIPS.filter(t=>query?clean(t.title+t.body).includes(query):!axis||t.links.some(id=>CRITIQUES.find(c=>c.id===id)?.axis===axis));
  const results = CRITIQUES.filter(c=>clean([c.title,c.why,c.heard,...c.fix].join("")).includes(query));
  const categories: Axis[] = ["delivery", "nonverbal", "content", "qa"];
  useEffect(() => {
    if (focus) document.querySelector<HTMLElement>(`#c-${focus} summary`)?.focus({preventScroll:true});
    if (focus) document.getElementById(`c-${focus}`)?.scrollIntoView({ block: "start" });
  }, [focus]);
  return (
    <>
      <header className="top">
        <h1>팁북</h1>
      </header>
      <div className="tip-tools">
        <label className="field">
          <input type="search" placeholder="궁금한 점 검색 · 속도, 시선, 답변…" aria-label="팁 검색" value={filter} onChange={e=>find(e.target.value)}/>
        </label>
        <div className="tip-cats" role="group" aria-label="팁 분류">
          {[null,...categories].map(a=><button key={a??"all"} aria-pressed={!query && axis===a} onClick={()=>{find("");setAxis(a)}}>{a ? AXIS_LABEL[a] : "전체"}</button>)}
        </div>
      </div>
      {query && <div className="row between"><span role="status">{results.length+hints.length ? "검색 결과 "+(results.length+hints.length)+"개" : "일치하는 팁이 없어요."}</span><button className="btn small" onClick={()=>find("")}>검색 지우기</button></div>}
      {hints.length > 0 && <section className="plain">
        <h2>발표 팁</h2>
        <ul className="tips grid">
          {hints.map((t) => (
            <li key={t.title}>
              <b>{t.title}</b>
              <p className="small">{t.body}</p>
            </li>
          ))}
        </ul>
      </section>}
      {categories.filter(a=>query?results.some(c=>c.axis===a):(!axis||a===axis)).map((ax) => (
        <section className="plain" key={ax}>
          <h2>{AXIS_LABEL[ax]}에서 듣는 지적</h2>
          {results.filter((c) => c.axis === ax).map((c) => (
            <details key={c.id} id={`c-${c.id}`} open={focus === c.id} onToggle={e=>{
              if(!e.currentTarget.isConnected)return;
              if(e.currentTarget.open)history.replaceState(null,"","#tips/"+c.id);
              else if(location.hash==="#tips/"+c.id)history.replaceState(null,"","#tips");
            }}>
              <summary>
                {c.title} {c.auto ? <small className="tag">자동 측정</small> : <small className="tag soft">직접 확인</small>}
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
                  권장 기준 · {thresholdText(c)}
                </p>
              )}

            </details>
          ))}
        </section>
      ))}
    </>
  );
}
