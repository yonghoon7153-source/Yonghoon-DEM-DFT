import type { Emotion } from "../lib/types.ts";
import type { Snapshot } from "../lib/sense.ts";
import { paceState } from "../lib/pace.ts";
import { say, type DialogueCtx } from "../lib/dialogue.ts";

// 연습 중에는 짧은 한 줄(yongsuni.ts live_*)만 띄운다. 여기 문장은 멈추고 들을 때와 결과의 시간 기록에 쓴다.
export const COACHING={
 pause:{tip:"D-PAUSE",face:"encourage",text:"천천히 숨을 쉬고, 다음 한 문장만 이어 볼까요?",casual:"천천히 숨 쉬고, 다음 한 문장만 이어 볼까?"},
 fast:{tip:"D-PACE",face:"listening",text:"조금 빨라졌어요. 다음 문장 끝에서 한 박자 쉬어 봐요.",casual:"조금 빨라졌어. 다음 문장 끝에서 한 박자 쉬어 봐."},
 filler:{tip:"D-FILLER",face:"nod",text:"‘음’이나 ‘어’ 대신 잠깐 쉬어도 괜찮아요.",casual:"‘음’이나 ‘어’ 대신 잠깐 쉬어도 괜찮아."},
 keyword:{tip:"C-KEYWORD",face:"thinking",text:"아직 언급하지 않은 핵심어를 한 가지 짚어 보세요.",casual:"아직 안 나온 핵심어가 있어. 하나만 짚어 봐."},
 close:{tip:"C-HOOK",face:"nod",text:"마무리할 시간이에요. 가장 중요한 한 문장을 남겨 주세요.",casual:"마무리할 시간이야. 가장 중요한 한 문장을 남겨 줘."},
 good:{tip:"D-PACE",face:"proud",text:"방금 20초 동안 듣기 편한 속도였어요. 이 흐름을 이어 가요.",casual:"방금 20초 동안 듣기 편한 속도였어. 이 흐름 그대로 가자."}
} as const satisfies Record<string,{tip:string;face:Emotion;text:string;casual:string}>;
export type CueKind=keyof typeof COACHING;
export interface Cue {kind:CueKind; text:string; face:Emotion; tip:string}
/** 멈추고 들을 때의 문장. 반말을 허락한 사이에는 반말로 읽는다. */
export const coachingText=(kind:CueKind,casual=false)=>COACHING[kind][casual?"casual":"text"];
/** 연습 화면에 잠깐 띄우는 한 줄. 내 핵심어가 들어갈 수 있어 소리로는 읽지 않는다. */
export const liveLine=(kind:CueKind,ctx:DialogueCtx,keyword="")=>say(`live_${kind}`,{...ctx,vars:{keyword}});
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
  return {kind,tip:cue.tip,face:cue.face,text:kind==="keyword" ? "‘"+missing+"’도 한 문장으로 연결해 볼까요?" : cue.text};
 };
}
