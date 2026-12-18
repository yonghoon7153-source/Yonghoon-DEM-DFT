import { useEffect, useSyncExternalStore } from "react";
import { checkVoice, observeVoice, unlockAudio, voiceStatus } from "../lib/voice.ts";
import { useVoiceLine } from "./useVoiceLine.ts";
import type { Settings } from "../lib/store.ts";

export default function ServerVoice({ settings }: { settings: Settings }) {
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
      <strong>Typecast 하은</strong>
      <p role="status" className="small" data-voice={status.phase}>
        {status.phase === "recorded" ? <>
          {voice.pending ? "하은 녹음 준비 중" : voice.speaking ? "하은 녹음 재생 중" : "하은 녹음 재생 가능"}
          <br />베타 · 실시간 합성 꺼짐
        </> : <>
          {status.message}
          {voice.pending ? " · 준비 중" : voice.speaking ? " · 하은 재생 중" : ""}
        </>}
      </p>
      <div className="row">
        <button
          type="button"
          className="btn small"
          disabled={busy || status.phase === "checking"}
          onClick={() => void checkVoice()}
        >
          연결 다시 확인
        </button>
        {settings.voiceOn && settings.voiceVolume > 0 && (
          <button
            type="button"
            className="btn small voice-sample"
            onClick={() => {
              if (busy) return voice.stop();
              unlockAudio();
              void voice.play("안녕하세요. [[pause 0.25]] 용순이예요. 같이 연습해 볼까요?", "encourage", 1);
            }}
          >
            {busy ? "멈추기" : "하은 목소리 듣기"}
          </button>
        )}
      </div>
      <p className="muted small">
        {status.phase === "recorded"
          ? "저장된 하은 음성과 대사가 일치할 때만 녹음을 재생해요. 새 문장은 합성하지 않아요."
          : "목소리를 켜면 이름·연습 수치가 포함될 수 있는 용순이 대사가 음성 합성을 위해 Typecast로 전송돼요. 발표 녹음은 보내지 않아요."}
      </p>
    </div>
  );
}
