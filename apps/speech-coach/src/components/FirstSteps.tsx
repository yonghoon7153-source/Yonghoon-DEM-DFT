import { useEffect, useRef, useState } from "react";
import { GENERAL } from "../data/talks.ts";
import type { AppApi } from "../App.tsx";

export function SampleReport(){
  return <details className="sample-report">
    <summary>예시 리포트 보기</summary>
    <p className="small">가상 연습 2분 · 내 기록에는 남지 않아요.</p>
    <dl>
      <dt>말속도</dt><dd>분당 310음절</dd>
      <dt>군말</dt><dd>분당 6회</dd>
      <dt>핵심어</dt><dd>3개 중 2개</dd>
    </dl>
    <p>속도는 듣기 편했어요. 다음에는 ‘음’ 대신 한 박자 쉬고, 빠뜨린 ‘예산’을 결론에 넣어 보세요.</p>
    <p className="muted small">받아쓰기 결과가 없거나 불확실하면 일부 항목은 미측정으로 표시돼요.</p>
  </details>;
}

export function FirstSteps({app}:{app:AppApi}){
  const [topic,setTopic]=useState("");
  const [next,setNext]=useState(false);
  const heading=useRef<HTMLHeadingElement>(null);
  useEffect(()=>{if(next)heading.current?.focus()},[next]);
  const {go,update}=app;
  return <section className="card quick" aria-labelledby="first-title">
    <h2 id="first-title">첫 연습을 시작해 볼까요?</h2>
    {next ? <>
      <h3 tabIndex={-1} ref={heading}>2단계 · 누구에게 말할까요?</h3>
      <p>{topic.trim()}</p>
      <button className="link" onClick={()=>setNext(false)}>주제 수정</button>
      <p className="small">청중을 선택하면 연습 준비로 이동해요.</p>
      <div className="seg">{Object.entries(GENERAL).map(([personaId,a])=>
        <button key={personaId} onClick={()=>go({name:"live",reprise:{personaId,talkId:"topic",topic:topic.trim()}})}>{a.name}</button>)}</div>
    </> : <form onSubmit={e=>{e.preventDefault();if(topic.trim())setNext(true)}}>
      <label className="field"><span>1단계 · 한 문장으로 주제 정하기</span>
        <input maxLength={80} placeholder="예: 우리 팀의 새 아이디어" value={topic} onChange={e=>setTopic(e.target.value)}/>
      </label>
      <button type="submit" disabled={!topic.trim()} className="btn primary">다음 · 청중 고르기</button>
    </form>}
    <SampleReport/>
    <div className="row between">
      <button className="link" onClick={()=>go({name:"live"})}>건너뛰기</button>
      <button className="link" onClick={()=>update(d=>({...d,flags:{...d.flags,"welcome:v2":true}}))}>안내 닫기</button>
    </div>
  </section>;
}

export function Notices(){
  return <footer className="legal-links">
    <a href="/privacy/" target="_blank" rel="noopener">개인정보처리방침<span className="visually-off"> 새 창</span></a>
    <a href="/terms/" target="_blank" rel="noopener">이용약관<span className="visually-off"> 새 창</span></a>
  </footer>;
}
