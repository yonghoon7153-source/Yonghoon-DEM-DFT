import { useLayoutEffect, useRef, type ReactNode } from "react";

export default function ReviewDialog({title,children,cancel,closeLabel="취소"}:{
  title:string; children:ReactNode; cancel:()=>void; closeLabel?:string
}){
  const ref=useRef<HTMLDialogElement>(null);
  useLayoutEffect(()=>{
    const dialog=ref.current!;
    dialog.showModal();
    dialog.querySelector("button")?.focus();
    return ()=>dialog.close();
  },[]);
  return <dialog ref={ref} className="review-dialog" aria-labelledby="review-title"
    onCancel={e=>{e.preventDefault();cancel()}}>
    <div className="row between"><h2 id="review-title">{title}</h2>
      <button type="button" className="btn ghost small" onClick={cancel}>{closeLabel}</button>
    </div>
    {children}
  </dialog>;
}
