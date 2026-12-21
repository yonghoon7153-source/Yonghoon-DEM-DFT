import { useEffect, useRef, useState } from "react";
import ReviewDialog from "./ReviewDialog.tsx";
import { GENERAL } from "../data/talks.ts";
import { speechCopy } from "../lib/coachingChoice.ts";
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

function StorageNote() {
  return <p className="small muted">녹화는 PC 리뷰 서버나 Google Drive로 직접 전송을 요청하기 전까지 이 기기에만 남아요. <a href="/privacy/" target="_blank" rel="noopener">개인정보처리방침<span className="visually-off"> 새 창</span></a></p>;
}

export function PracticeGuide({close}:{close:()=>void}) {
  return <ReviewDialog title="연습 안내" cancel={close} closeLabel="닫기">
    <p>오늘의 미션은 ‘오늘 연습 시작’에서, 자유 연습은 아래 ‘연습’ 탭에서 시작해요.</p>
    <p>{speechCopy().guide} 마이크와 카메라 없이 시간과 질문만 연습하려면 ‘수동 연습’을 눌러 주세요.</p>
    <SampleReport/>
    <StorageNote/>
  </ReviewDialog>;
}

export function FirstSteps({app, missionId, close}:{app:AppApi; missionId:string; close:()=>void}){
  const [topic,setTopic]=useState("");
  const [next,setNext]=useState(false);
  const heading=useRef<HTMLHeadingElement>(null);
  const input=useRef<HTMLInputElement>(null);
  useEffect(()=>{if(next)heading.current?.focus()},[next]);
  function prepare(personaId?:string) {
    app.update(d=>({...d,flags:{...d.flags,"welcome:v2":true}}));
    // 여기서 고른 주제와 청중은 다시 묻지 않는다. 연습 준비를 건너뛰고 측정 방식 창을 연다.
    app.go(personaId
      ? {name:"live",missionId,reprise:{personaId,talkId:"topic",topic:topic.trim()},devices:true}
      : {name:"live",missionId});
  }
  return <ReviewDialog title="첫 연습" cancel={close} closeLabel="닫기">
    <div className="quick">
      {next ? <>
        <h3 tabIndex={-1} ref={heading}>2단계 · 누구에게 말할까요?</h3>
        <p>{topic.trim()}</p>
        <button className="link" onClick={()=>{
          setNext(false);
          requestAnimationFrame(()=>input.current?.focus());
        }}>주제 수정</button>
        <p className="muted">청중을 고르면 측정 방식만 정하고 바로 시작해요. 주제와 청중은 이번 연습에만 적용돼요.</p>
        <div className="seg">{Object.entries(GENERAL).map(([personaId,a])=>
          <button key={personaId} onClick={()=>prepare(personaId)}>{a.name}</button>)}</div>
      </> : <>
        <form onSubmit={e=>{e.preventDefault();if(topic.trim())setNext(true)}}>
          <label className="field"><span>1단계 · 한 문장으로 주제 정하기</span>
            <input ref={input} maxLength={80} placeholder="예: 우리 팀의 새 아이디어" value={topic} onChange={e=>setTopic(e.target.value)}/>
          </label>
          <button type="submit" disabled={!topic.trim()} className="btn primary">다음 · 청중 고르기</button>
        </form>
        <button type="button" className="link skip-topic" onClick={()=>prepare()}>주제 없이 연습 준비로</button>
        <SampleReport/>
        <StorageNote/>
      </>}
    </div>
  </ReviewDialog>;
}

export function Notices({onGuide}:{onGuide?:()=>void}){
  return <footer className="legal-links">
    {onGuide && <button type="button" aria-haspopup="dialog" onClick={onGuide}>연습 안내</button>}
    <a href="/privacy/" target="_blank" rel="noopener">개인정보처리방침<span className="visually-off"> 새 창</span></a>
    <a href="/terms/" target="_blank" rel="noopener">이용약관<span className="visually-off"> 새 창</span></a>
  </footer>;
}
