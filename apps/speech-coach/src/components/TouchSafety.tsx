import {createContext,useContext,useRef,useState,useLayoutEffect,type ReactNode} from 'react';
import {dragVolume,duplicate,isSweep,stepVolume} from '../lib/touchSafety.ts';

type Request={title:string; detail:string; action:string; apply:()=>void; high?:boolean;cancel?:()=>void};
const Guard=createContext<((r:Request)=>void)|null>(null);
export const useGuard=()=>useContext(Guard)!;
export const useOptionalGuard=()=>useContext(Guard);

function Question({request,close}:{request:Request;close:()=>void}){
 const dismiss=()=>{close();request.cancel?.()};
 const dialog=useRef<HTMLDialogElement>(null);
 useLayoutEffect(()=>{
   const el=dialog.current!;
   el.showModal();
   el.querySelector('button')?.focus();
   return ()=>el.close();
 },[]);
 return <dialog className="pref-dialog" ref={dialog} aria-labelledby="ask-title" aria-describedby="ask-info"
    onCancel={e=>{e.preventDefault();dismiss()}}>
   <h2 id="ask-title">{request.title}</h2>
   <p id="ask-info">{request.detail}</p>
   <div><button type="button" onClick={dismiss}>취소</button>
   <button type="button" className={request.high?'critical':'approve'}
     onClick={()=>{close();request.apply()}}>{request.action}</button></div>
 </dialog>
}

// Keep native keyboard/assistive clicks (detail 0). A cancelled pointer never commits.
export function TouchSafety({children}:{children:ReactNode}){
 const [ask,setAsk]=useState<Request|null>(null);
 const pointer=useRef<{x:number;y:number;id:number;bad:boolean;target:HTMLElement}|null>(null);
 const scroll=useRef(-Infinity);
 const prior=useRef<{target:Element;time:number;x:number;y:number}|null>(null);
 const cancel=()=>{const a=pointer.current;if(a){a.bad=true;delete a.target.dataset.pressing}};
 return <Guard.Provider value={setAsk}><div className="guarded"
  onScrollCapture={e=>{if((e.target as Element).classList?.contains('settings-scroll')){scroll.current=performance.now();cancel()}}}
  onPointerDownCapture={e=>{
    if(!e.isPrimary){cancel();return}
    const target=(e.target as HTMLElement).closest<HTMLElement>('button,summary,input,select')||e.target as HTMLElement;
    const bad=e.pointerType==='touch'&&!target.closest('dialog')&&performance.now()-scroll.current<110;
    pointer.current={x:e.clientX,y:e.clientY,id:e.pointerId,bad,target};
    if(!bad)target.dataset.pressing='true';
    else if(target.classList.contains('drag-area'))e.stopPropagation();
  }}
  onPointerMoveCapture={e=>{
    const a=pointer.current;
    if(a&&a.id===e.pointerId&&isSweep(e.clientX-a.x,e.clientY-a.y))cancel();
  }}
  onPointerCancelCapture={cancel}
  onPointerUpCapture={e=>{
    const a=pointer.current;
    if(a){delete a.target.dataset.pressing;if(isSweep(e.clientX-a.x,e.clientY-a.y))cancel()}
  }}
  onClickCapture={e=>{
    if(e.detail===0)return;
    const a=pointer.current;pointer.current=null;
    const el=(e.target as Element).closest('button,summary,input,select');
    if(!el)return;
    const prev=prior.current,time=performance.now();
    const repeat=prev&&duplicate(time-prev.time)&&(el===prev.target||Math.hypot(e.clientX-prev.x,e.clientY-prev.y)<24);
    if(a?.bad||repeat||el.matches('dialog .critical')&&prev&&duplicate(time-prev.time)){e.preventDefault();e.stopPropagation();return}
    prior.current={target:el,time,x:e.clientX,y:e.clientY};
  }}>
  {children}
  {ask&&<Question request={ask} close={()=>setAsk(null)}/>}
 </div></Guard.Provider>
}

export function Volume({value,commit}:{value:number;commit:(v:number)=>void}){
 const [draft,setDraft]=useState<number|null>(null);
 const start=useRef<{id:number;x:number;y:number;width:number;value:number}|null>(null);
 const shown=draft??value;
 function reset(){start.current=null;setDraft(null)}
 return <>
  <div className="pref-title"><strong id="label-voiceVolume">목소리 크기</strong>
   <span className="pref-number">{draft!==null?'미리보기 ':''}{Math.round(shown*100)}%</span></div>
  <div className="level">
   <button type="button" aria-label="목소리 크기 5% 줄이기" disabled={value===0} onClick={()=>commit(stepVolume(value-.05))}>−</button>
   <div className="rail">
    <input type="range" min="0" max="1" step="0.05" aria-labelledby="label-voiceVolume"
     aria-describedby="help-voiceVolume when-voiceVolume" aria-valuetext={Math.round(shown*100)+'%'}
     value={shown} onChange={e=>commit(stepVolume(+e.target.value))}/>
    <div className="drag-area" aria-hidden="true"
     onPointerDown={e=>{
       if(!e.isPrimary||e.button!==0){reset();return}
       const r=e.currentTarget.getBoundingClientRect(),width=r.width-24;
       if(Math.abs(e.clientX-r.left-12-width*value)>22)return;
       e.currentTarget.setPointerCapture(e.pointerId);
       start.current={id:e.pointerId,x:e.clientX,y:e.clientY,width,value};
     }}
     onPointerMove={e=>{
       const a=start.current;if(!a||a.id!==e.pointerId)return;
       const x=e.clientX-a.x,y=e.clientY-a.y;
       if(Math.abs(y)>24||Math.abs(y)>=6&&Math.abs(y)>=Math.abs(x))return reset();
       if(isSweep(x,y)||draft!==null)setDraft(dragVolume(a.value,x,y,a.width));
     }}
     onPointerUp={e=>{
       const a=start.current;reset();if(!a||a.id!==e.pointerId||Math.abs(e.clientY-a.y)>24)return;
       const next=dragVolume(a.value,e.clientX-a.x,e.clientY-a.y,a.width);
       if(next!==value)commit(next);
     }}
     onPointerCancel={reset} onLostPointerCapture={reset}/>
   </div>
   <button type="button" aria-label="목소리 크기 5% 키우기" disabled={value===1} onClick={()=>commit(stepVolume(value+.05))}>+</button>
  </div>
 </>
}
