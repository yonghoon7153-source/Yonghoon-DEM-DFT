import { stopVoice } from "../lib/voice.ts";
import { useEffect, useState } from "react";
import type { SessionRecord } from "../lib/types.ts";
import { getClips } from "../lib/videoStore.ts";
import { fileExtension, PLAYBACK_FAILED } from "../lib/recording.ts";

// 목록만 열었을 때는 동영상을 읽지 않는다. 열린 파일 한 개에만 URL을 발급한다.
export default function RecordingPlayer({ media }: { media: NonNullable<SessionRecord["video"]> }) {
  const [open, setOpen] = useState(false);
  const [files, setFiles] = useState<Blob[]>([]);
  const [index, setIndex] = useState(0);
  const [src, setSrc] = useState("");
  const [error, setError] = useState("");
  const file = files[index];

  useEffect(() => {
    if (!open) return;
    let active = true;
    setError("");
    void getClips(media.key).then((clips) => {
      if (!active) return;
      if (!clips.length) setError("이 주소의 기기 저장소에서 파일을 찾지 못했어요. 녹화한 브라우저에서 열어 보세요.");
      setFiles(clips);
    }).catch(() => {
      if (active) setError("저장소에 접근할 수 없어요. 사이트 데이터 허용 여부를 확인해 주세요.");
    });
    return () => { active = false; };
  }, [open, media.key]);

  useEffect(() => {
    if (!file) return;
    try {
      const url = URL.createObjectURL(file);
      setSrc(url);
      return () => URL.revokeObjectURL(url);
    } catch { setError("이 브라우저는 기기 파일을 열 수 없어요. 브라우저를 업데이트한 뒤 다시 열어 주세요."); }
  }, [file]);

  const pick = (i: number) => { setSrc(""); setError(""); setIndex(i); };
  return (
    <div className="recording-player">
      <button className="btn small" aria-expanded={open} onClick={() => {
        if (open) { pick(0); setFiles([]); }
        setOpen(!open);
      }}>{open ? "닫기" : media.mime.startsWith("audio/") ? "녹음 듣기" : "녹화 보기"}</button>
      {open && <>
        {files.length > 1 && (
          <label className="field"><span>녹화 구간</span>
            <select value={index} onChange={(e) => pick(Number(e.target.value))}>
              {files.map((clip, i) => <option key={i} value={i}>{i + 1} / {files.length} · {fileExtension(clip.type).toUpperCase()}</option>)}
            </select>
          </label>
        )}
        {file && src && <>
          {file.type.startsWith("audio/")
            ? <audio key={src} controls onPlay={stopVoice} preload="metadata" src={src} onError={() => setError(PLAYBACK_FAILED)} />
            : <video key={src} controls onPlay={stopVoice} playsInline preload="metadata" src={src} onError={() => setError(PLAYBACK_FAILED)} />}
          <a className="link" href={src} target="_blank" rel="noopener noreferrer"
            download={`practice-${media.key}-${index + 1}.${fileExtension(file.type)}`}>
            파일 내려받기 · {(file.size / 1048576).toFixed(1)} MB
          </a>
        </>}
        {error && <p role="status" className="warn-box small">{error}</p>}
      </>}
    </div>
  );
}
