import type {SessionRecord} from "./types.ts";
import type {AppData} from "./store.ts";
import {sttSupported} from "./sense.ts";
import {opened} from "./deviceGates.ts";

export type Measurement = {camera:boolean; speech:boolean; localOnly?:boolean};
/** 연습 중 받아쓰기를 열어 둔 기기인가. iPhone · iPad 는 실기기 시험 T3 · T4 결과로 정한다 (deviceGates). */
export const speechOpen = () => opened("liveSpeech");
/** 이 기기에서 실제로 잴 수 있는 것. 받아쓰기가 없거나 닫아 둔 기기는 켜 두어도 말속도와 군말이 나오지 않는다. */
export const usable = ({camera,speech}:Measurement, open=speechOpen()):Measurement => ({camera, speech:speech && open && sttSupported()});
export const NO_SPEECH = "iPhone과 iPad에서는 연습 중 받아쓰기를 쓰지 않아 말속도·군말을 재지 않아요.";
/** 받아쓰기를 연 기기와 닫은 기기의 안내. 닫힌 기기에는 켤 수 없는 것을 켜라고 하지 않는다. */
export const speechCopy = (open=speechOpen()) => open ? {
  first:"시작할 때 고르면 말속도와 군말, 시선도 재요.",
  guide:"말속도와 군말은 받아쓰기로, 시선은 카메라로 확인해요.",
  remember:"처음 한 번 선택하면 카메라와 받아쓰기 기본값으로 기억해요.",
  full:"시선·말속도·군말까지 확인",
  fullNote:"카메라는 기기에서 분석해요. MediaPipe 사용·성능 통계는 Google로, 받아쓰기 음성은 브라우저에 따라 Google·Apple 등으로 전송될 수 있어요. 권한을 허용해도 인식 상태에 따라 결과가 달라져요.",
  fullStart:"전체 코칭으로 시작 · 외부 전송 동의",
  off:"받아쓰기가 꺼져 있었어요.",
  retry:"다음 연습 준비에서 카메라와 받아쓰기를 켜고 권한을 확인해 주세요.",
} : {
  first:"시작할 때 고르면 시선도 재요.",
  guide:"소리 크기와 멈춤은 마이크로, 시선은 카메라로 확인해요.",
  remember:"처음 한 번 선택하면 카메라 기본값으로 기억해요.",
  full:"시선·자세까지 확인",
  fullNote:"카메라는 기기에서 분석해요. MediaPipe 사용·성능 통계는 Google로 전송될 수 있어요. "+NO_SPEECH,
  fullStart:"카메라까지 켜고 시작 · 외부 전송 동의",
  off:NO_SPEECH,
  retry:"다음 연습 준비에서 카메라를 켜고 권한을 확인해 주세요.",
};
/** 저장해 둔 측정 방식. 아직 고르지 않았으면 무엇을 골라도 미션이 그대로이도록 마이크만으로 본다. */
export const savedMeasurement = ({flags,settings}:Pick<AppData,"flags"|"settings">):Measurement =>
  usable(flags["measurement:v1"] ? {camera:settings.useCamera, speech:settings.useStt} : {camera:false, speech:false});
export function missingNotice({camera,speech:wanted}:Measurement, open=speechOpen()){
  const speech=wanted && open;
  if(camera && !open) return NO_SPEECH;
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
export function unavailable(rec:Pick<SessionRecord,"measurement"|"summary">, open=speechOpen()){
  const {measurement:m,summary:s}=rec;
  const reasons:string[]=[];
  if(!s.micAvailable) reasons.push("마이크를 사용할 수 없어 소리 크기와 멈춤을 측정하지 못했어요.");
  else if(s.volumeAvailable===false) reasons.push("이 브라우저에서 소리 크기 분석을 사용할 수 없었어요.");
  if(s.rateCheck==="short" || s.rateCheck==="over"){
    reasons.push("말속도·군말 측정 부족 · "+(s.rateCheck==="short"?"말한 시간이 전체의 10%보다 짧게 잡혔어요.":"말한 시간이 받아쓴 글자에 비해 너무 짧게 잡혔어요.")+" 마이크를 가까이 두고 조금 더 크게 말해 주세요.");
  } else if(!s.sttAvailable || s.uncertain || s.syllablesPerMin==null || s.fillersPerMin==null){
    const why=m?.speech===false?speechCopy(open).off:!s.micAvailable?"마이크를 사용할 수 없었어요.":s.uncertain?"받아쓰기 신뢰도가 낮거나 확인되지 않았어요.":"인식 가능한 발화가 부족하거나 브라우저에서 받아쓰기를 사용할 수 없었어요.";
    reasons.push("말속도·군말 중 미측정 항목이 있어요. "+why);
  }
  if(!s.camAvailable || s.cameraFacingPct==null) reasons.push("시선 미측정 · "+(m?.camera===false?"카메라가 꺼져 있었어요.":"권한이나 기기 상태, 얼굴 인식 상태를 확인하세요."));
  return reasons;
}
