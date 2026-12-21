import type { Emotion } from "../lib/types.ts";
import type { Snapshot } from "../lib/sense.ts";
import { paceState } from "../lib/pace.ts";

export const COACHING={
 pause:{tip:"D-PAUSE",face:"encourage",text:"천천히 숨을 쉬고, 다음 한 문장만 이어 볼까요?"},
 fast:{tip:"D-PACE",face:"listening",text:"조금 빨라졌어요. 다음 문장 끝에서 한 박자 쉬어 봐요."},
 filler:{tip:"D-FILLER",face:"nod",text:"‘음’이나 ‘어’ 대신 잠깐 쉬어도 괜찮아요."},
 keyword:{tip:"C-KEYWORD",face:"thinking",text:"아직 언급하지 않은 핵심어를 한 가지 짚어 보세요."},
 close:{tip:"C-HOOK",face:"nod",text:"마무리할 시간이에요. 가장 중요한 한 문장을 남겨 주세요."},
 good:{tip:"D-PACE",face:"proud",text:"방금 20초 동안 듣기 편한 속도였어요. 이 흐름을 이어 가요."}
} as const satisfies Record<string,{tip:string;face:Emotion;text:string}>;
export type CueKind=keyof typeof COACHING;
export interface Cue {kind:CueKind; text:string; face:Emotion; tip:string}
export function coach(){
 let last=-Infinity;
 const seen=new Map<CueKind,number>();
 return (sample:Snapshot, goal:number, min:number,max:number, mic:boolean, missing?:string):Cue|null=>{
  const {t,speaking,silenceSec,pace20s:pace,fillersLastMin:count,sttOk}=sample;
  if(t<12 || t-last<30) return null;
  const speed=paceState(pace,{min,max});
  const closing=t>=goal-Math.min(20,goal*.15);
  const kind=closing ? "close" :
    mic&&!speaking&&silenceSec>=7 ? "pause" :
    mic&&speed==="fast" ? "fast" :
    mic&&count!=null&&count>=6 ? "filler" :
    mic&&sttOk&&missing&&t>=goal*.6 ? "keyword" :
    mic&&speaking&&t>=20&&speed==="ok"&&count!=null&&count<=2 ? "good" : null;
  if(!kind || (kind!=="close"&&goal-t<=50)) return null;
  const before=seen.get(kind);
  if(before!==undefined && (kind==="close"||kind==="keyword"||t-before<75)) return null;
  last=t;
  seen.set(kind,t);
  const cue=COACHING[kind];
  return {kind,...cue,text:kind==="keyword" ? "‘"+missing+"’도 한 문장으로 연결해 볼까요?" : cue.text};
 };
}
