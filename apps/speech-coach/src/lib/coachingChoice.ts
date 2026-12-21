import type {SessionRecord} from "./types.ts";

export type Measurement = {camera:boolean; speech:boolean; localOnly?:boolean};
export function missingNotice({camera,speech}:Measurement){
  if(camera && speech) return "카메라와 받아쓰기를 사용해요. 권한과 인식 상태에 따라 일부 결과가 빠질 수 있어요.";
  if(!camera && !speech) return "마이크로 소리 크기·멈춤·시간을 확인해요. 말속도·군말·시선은 측정하지 않아요.";
  return camera ? "받아쓰기가 꺼져 말속도·군말을 측정하지 않아요." : "카메라가 꺼져 시선과 자세를 측정하지 않아요.";
}
export function unavailable(rec:Pick<SessionRecord,"measurement"|"summary">){
  const {measurement:m,summary:s}=rec;
  const reasons:string[]=[];
  if(!s.micAvailable) reasons.push("마이크를 사용할 수 없어 소리 크기와 멈춤을 측정하지 못했어요.");
  else if(s.volumeAvailable===false) reasons.push("이 브라우저에서 소리 크기 분석을 사용할 수 없었어요.");
  if(!s.sttAvailable || s.uncertain || s.syllablesPerMin==null || s.fillersPerMin==null){
    const why=m?.speech===false?"받아쓰기가 꺼져 있었어요.":!s.micAvailable?"마이크를 사용할 수 없었어요.":s.uncertain?"받아쓰기 신뢰도가 낮거나 확인되지 않았어요.":"인식 가능한 발화가 부족하거나 브라우저에서 받아쓰기를 사용할 수 없었어요.";
    reasons.push("말속도·군말 중 미측정 항목이 있어요. "+why);
  }
  if(!s.camAvailable || s.cameraFacingPct==null) reasons.push("시선 미측정 · "+(m?.camera===false?"카메라가 꺼져 있었어요.":"권한이나 기기 상태, 얼굴 인식 상태를 확인하세요."));
  return reasons;
}
