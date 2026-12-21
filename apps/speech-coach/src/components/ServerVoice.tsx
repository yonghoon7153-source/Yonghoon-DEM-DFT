import { useEffect, useSyncExternalStore, type ReactNode } from "react";
import { checkVoice, observeVoice, unlockAudio, voiceStatus } from "../lib/voice.ts";
import { useVoiceLine } from "./useVoiceLine.ts";
import type { Settings } from "../lib/store.ts";
import ReviewDialog from "./ReviewDialog.tsx";

// A same-origin status GET never includes the personal coaching line.
export function voiceAvailable(status=voiceStatus()){
  return navigator.onLine!==false && (status.phase==="ready" || status.phase==="recorded");
}

export function useVoiceAvailability(){
  const status=useSyncExternalStore(observeVoice,voiceStatus);
  const ready=voiceAvailable(status);
  const message=!navigator.onLine || status.phase==="failed" ? "지금은 용순이 목소리를 사용할 수 없어요. 자막으로 계속할 수 있어요."
    : status.phase==="checking" ? "목소리 연결을 확인하고 있어요." : status.message;
  const consent=status.phase==="recorded"
    ? "지금은 하은 녹음이 있는 문장만 들려요. 실시간 합성이 켜지면 이름·주제·연습 수치가 포함될 수 있는 코칭 문장을 Typecast로 보내요."
    : "이름·주제·연습 수치가 담길 수 있는 코칭 문장을 Typecast로 보내요. 발표 녹음은 보내지 않아요.";
  return {status,ready,message,consent};
}

export function VoicePrompt({volume,close,enable}:{volume:number;close:()=>void;enable:()=>void}){
  const {status,ready,message,consent}=useVoiceAvailability();
  return <ReviewDialog title="용순이 목소리로 듣기" cancel={close} closeLabel="자막만 보기">
    {volume===0 ? <p role="status">목소리 크기가 0%예요. 설정에서 음량을 높인 뒤 다시 시도해 주세요.</p>
      : ready ? <>
        <p>{consent} 설정에서 언제든 끌 수 있어요.</p>
        <button type="button" className="btn primary" onClick={enable}>동의하고 켜기</button>
      </> : <>
        <p role="status">{message}</p>
        {status.phase!=="checking" && <button type="button" className="btn" onClick={()=>void checkVoice()}>연결 다시 확인</button>}
      </>}
  </ReviewDialog>;
}

export default function ServerVoice({ settings,children }: { settings: Settings; children?: ReactNode }) {
  const {status,ready,message,consent}=useVoiceAvailability();
  // The explicitly named sample must never play with a device voice.
  const voice = useVoiceLine({ ...settings, voiceBrowserFallback: false });
  useEffect(() => {
    // 목록 조회 성공이 앞서 발생한 합성 오류(예: 잔여량 부족)를 덮지 않게 한다.
    if (voiceStatus().phase === "failed") return;
    const id = setTimeout(() => void checkVoice(), 0);
    return () => clearTimeout(id);
  }, []);
  const busy = voice.pending || voice.speaking;
  return (
    <div className="server-voice">
      <p role="status" id="voice-availability" className="small" data-voice={status.phase}>
        {ready && status.phase === "recorded" ? "하은 녹음 전용 · 실시간 합성 꺼짐" : message}
        {voice.pending ? " · 준비 중" : voice.speaking ? " · 재생 중" : ""}
      </p>
      <div className="row">
        {(
          <button
            type="button"
            className="btn small voice-sample" disabled={!busy && (!ready || !settings.voiceOn || settings.voiceVolume===0)}
            onClick={() => {
              if (busy) return voice.stop();
              unlockAudio();
              void voice.play("안녕하세요. [[pause 0.25]] 용순이예요. 같이 연습해 볼까요?", "encourage", 1);
            }}
          >
            {voice.pending ? "준비 중 · 취소" : voice.speaking ? "멈추기" : "목소리 미리 듣기"}
          </button>
        )}
        <button type="button" className="btn small" disabled={busy || status.phase==="checking"}
          onClick={()=>void checkVoice()}>연결 다시 확인</button>
      </div>
      {children}
      {ready && <p className="muted small">{consent}</p>}
    </div>
  );
}
