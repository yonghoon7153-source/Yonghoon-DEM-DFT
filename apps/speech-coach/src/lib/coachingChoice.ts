import type {SessionRecord} from "./types.ts";
import type {AppData} from "./store.ts";
import {sttSupported} from "./sense.ts";

export type Measurement = {camera:boolean; speech:boolean; localOnly?:boolean};
/** 이 기기에서 실제로 잴 수 있는 것. 받아쓰기가 없는 브라우저는 켜 두어도 말속도와 군말이 나오지 않는다. */
export const usable = ({camera,speech}:Measurement):Measurement => ({camera, speech:speech && sttSupported()});
/** 저장해 둔 측정 방식. 아직 고르지 않았으면 무엇을 골라도 미션이 그대로이도록 마이크만으로 본다. */
export const savedMeasurement = ({flags,settings}:Pick<AppData,"flags"|"settings">):Measurement =>
  usable(flags["measurement:v1"] ? {camera:settings.useCamera, speech:settings.useStt} : {camera:false, speech:false});
export function missingNotice({camera,speech}:Measurement){
  if(camera && speech) return "카메라와 받아쓰기를 사용해요. 권한과 인식 상태에 따라 일부 결과가 빠질 수 있어요.";
  if(!camera && !speech) return "마이크로 소리 크기·멈춤·시간을 확인해요. 말속도·군말·시선은 측정하지 않아요.";
  return camera ? "받아쓰기가 꺼져 말속도·군말을 측정하지 않아요." : "카메라가 꺼져 시선과 자세를 측정하지 않아요.";
}
/** 연습 중 안내에 이어지는 팁. 결과에서 재지 못한 항목의 안내는 근거가 없어서 뺀다. */
export function relatedTips(rec:Pick<SessionRecord,"timeline"|"summary">){
  const {syllablesPerMin,fillersPerMin}=rec.summary;
  const seen=new Map<string,string>();
  for(const x of rec.timeline??[]){
    if(x.kind!=="nudge" || !x.ref || seen.has(x.ref)) continue;
    if(x.ref==="D-PACE"&&syllablesPerMin==null || x.ref==="D-FILLER"&&fillersPerMin==null) continue;
    seen.set(x.ref,x.text);
  }
  return [...seen].map(([ref,text])=>({ref,text}));
}
export function unavailable(rec:Pick<SessionRecord,"measurement"|"summary">){
  const {measurement:m,summary:s}=rec;
  const reasons:string[]=[];
  if(!s.micAvailable) reasons.push("마이크를 사용할 수 없어 소리 크기와 멈춤을 측정하지 못했어요.");
  else if(s.volumeAvailable===false) reasons.push("이 브라우저에서 소리 크기 분석을 사용할 수 없었어요.");
  if(s.rateCheck==="short" || s.rateCheck==="over"){
    reasons.push("말속도·군말 측정 부족 · "+(s.rateCheck==="short"?"말한 시간이 전체의 10%보다 짧게 잡혔어요.":"말한 시간이 받아쓴 글자에 비해 너무 짧게 잡혔어요.")+" 마이크를 가까이 두고 조금 더 크게 말해 주세요.");
  } else if(!s.sttAvailable || s.uncertain || s.syllablesPerMin==null || s.fillersPerMin==null){
    const why=m?.speech===false?"받아쓰기가 꺼져 있었어요.":!s.micAvailable?"마이크를 사용할 수 없었어요.":s.uncertain?"받아쓰기 신뢰도가 낮거나 확인되지 않았어요.":"인식 가능한 발화가 부족하거나 브라우저에서 받아쓰기를 사용할 수 없었어요.";
    reasons.push("말속도·군말 중 미측정 항목이 있어요. "+why);
  }
  if(!s.camAvailable || s.cameraFacingPct==null) reasons.push("시선 미측정 · "+(m?.camera===false?"카메라가 꺼져 있었어요.":"권한이나 기기 상태, 얼굴 인식 상태를 확인하세요."));
  return reasons;
}
