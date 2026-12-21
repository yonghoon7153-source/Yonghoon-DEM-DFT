import { useEffect, useSyncExternalStore, type ReactNode } from "react";
import { checkVoice, observeVoice, unlockAudio, voiceStatus } from "../lib/voice.ts";
import { useVoiceLine } from "./useVoiceLine.ts";
import type { Settings } from "../lib/store.ts";

export default function ServerVoice({ settings,children }: { settings: Settings; children?: ReactNode }) {
  const status = useSyncExternalStore(observeVoice, voiceStatus);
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
      <p role="status" className="small" data-voice={status.phase}>
        {status.phase === "recorded" ? "하은 녹음 전용 · 실시간 합성 꺼짐" : status.message}
        {voice.pending ? " · 준비 중" : voice.speaking ? " · 재생 중" : ""}
      </p>
      <div className="row">
        {(
          <button
            type="button"
            className="btn small voice-sample" disabled={!busy && (!settings.voiceOn || settings.voiceVolume===0)}
            onClick={() => {
              if (busy) return voice.stop();
              unlockAudio();
              void voice.play("안녕하세요. [[pause 0.25]] 용순이예요. 같이 연습해 볼까요?", "encourage", 1);
            }}
          >
            {voice.pending ? "준비 중 · 취소" : voice.speaking ? "멈추기" : "용순이 목소리 듣기"}
          </button>
        )}
        <button type="button" className="btn small" disabled={busy || status.phase==="checking"}
          onClick={()=>void checkVoice()}>연결 다시 확인</button>
      </div>
      {children}
      <p className="muted small">
        {status.phase==="recorded" ? "저장된 대사만 들려요. 다른 문장은 자막으로 보여요."
          : "합성할 대사만 Typecast에 보내요. 이름과 연습 수치가 들어갈 수 있어요. 발표 녹음은 보내지 않아요."}
      </p>
    </div>
  );
}
