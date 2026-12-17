import { useEffect, useRef, useState } from "react";
import type { AppApi } from "../App.tsx";
import type { SessionRecord, VisualSummary } from "../lib/types.ts";
import { getClips } from "../lib/videoStore.ts";
import { analyzeVideos } from "../lib/videoAnalysis.ts";
import { download, visualReportBlob } from "../lib/driveFiles.ts";
import { cancelSources } from "../lib/drive.ts";
import { SaveButton } from "./DrivePanel.tsx";

function Observation({ v }: { v: VisualSummary }) {
  const rows: [string, number | null, string][] = [
    ["얼굴 정면", v.facing, "%"],
    ["정면 시선 추정", v.gaze, "%"],
    ["미소 신호", v.smile, " / 1"],
    ["어깨 기울기", v.shoulderTilt, "°"],
    ["몸통 기울기", v.torsoLean, "°"],
    ["손동작 구간", v.gestures, "%"],
  ];
  const note = rows.every(([, value]) => value === null)
    ? "화면에 한 사람만 나오게 하고, 눈높이에 카메라를 두고 5초 이상 촬영해 보세요."
    : v.facing !== null && v.facing < 60
      ? "자료를 본 다음, 핵심 문장의 끝에서 카메라 쪽으로 얼굴을 돌려 보세요."
      : v.gaze !== null && v.gaze < 55
        ? "대본을 렌즈 옆에 두고, 결론을 말할 때 잠깐 정면을 봐요."
        : (v.shoulderTilt ?? 0) > 8 || (v.torsoLean ?? 0) > 10
          ? "먼저 카메라가 수평인지 보고, 어깨에 힘을 뺀 채 한 문장을 말해 보세요."
          : v.gestures === null
            ? "손동작도 보고 싶다면 양손과 어깨가 함께 보이게 화면을 넓혀 보세요."
            : "다시 볼 때 핵심 단어와 손동작이 같은 순간에 나오는지 확인해 보세요.";
  return (
    <div className="visual-observation">
      <p className="muted small">
        {v.source === "live" ? "실시간 카메라" : "영상 파일"} · {v.samples}개 표본
      </p>
      <dl>
        {rows.map(([title, value, unit]) => (
          <div key={title}>
            <dt>{title}</dt>
            <dd className={value === null ? "muted" : ""}>{value === null ? "측정 불가" : value + unit}</dd>
          </div>
        ))}
      </dl>
      <p className="visual-hint">{note}</p>
      <details>
        <summary>무엇을 기준으로 쟀나요?</summary>
        <p className="small">
          얼굴 {v.faceSamples}회 · 눈 {v.eyeSamples}회 · 어깨 {v.bodySamples}회 · 손목 이동 {v.wristSamples}회
        </p>
        <p className="small muted">
          관측이 5회 미만이면 측정 불가예요. 얼굴이 상하·좌우 15° 안에 있는 비율과, 눈을 뜬 표본에서 눈 방향까지
          정면에 가까운 비율을 따로 봐요. 미소는 입꼬리 움직임 신호의 평균이에요. 실제 눈 맞춤이나 기분을 판정할
          수는 없어요.
        </p>
        <p className="small muted">
          어깨는 수평선, 몸통은 어깨와 골반 중심을 잇는 선이 수직선에서 벗어난 평균 각도예요. 손동작은 어깨 중심에
          대한 손목 이동 속도가 초당 어깨너비의 55%를 넘은 구간 비율이에요. 촬영 각도와 가림에 영향을 받아요.
        </p>
      </details>
    </div>
  );
}

function Analyze({ media, onResult }: { media?: string; onResult: (v: VisualSummary) => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [progress, setProgress] = useState<number | null>(null);
  const [note, setNote] = useState("");
  const [warning, setWarning] = useState("");
  const running = useRef<AbortController | null>(null);
  const active = progress !== null;
  const supported = typeof AbortController === "function" && typeof WebAssembly !== "undefined";
  useEffect(
    () => () => {
      running.current?.abort();
      running.current = null;
    },
    [],
  );
  const start = async () => {
    if (running.current || !supported) return;
    const c = new AbortController();
    running.current = c;
    setNote("");
    setWarning("");
    setProgress(0);
    try {
      const files = media ? await getClips(media) : file ? [file] : [];
      if (c.signal.aborted) return;
      const v = await analyzeVideos(
        files,
        c.signal,
        (pct) => {
          if (!c.signal.aborted) setProgress(pct);
        },
        (msg) => {
          if (!c.signal.aborted) setWarning(msg);
        },
      );
      if (c.signal.aborted) return;
      onResult(v);
      setNote("분석을 마쳤어요. 아래에서 결과를 확인하세요.");
    } catch (e) {
      if (!c.signal.aborted)
        setNote(
          (e as Error).message === "video"
            ? "재생할 영상이 없거나 이 형식을 읽을 수 없어요. MP4 또는 WebM 영상을 선택해 주세요."
            : "분석 모델을 열 수 없어요. 연결과 브라우저 지원을 확인한 뒤 다시 시도해 주세요.",
        );
    } finally {
      if (running.current === c) {
        running.current = null;
        setProgress(null);
      }
    }
  };
  return (
    <div className="visual-control">
      {!media && (
        <label className="field">
          <span>기기에서 영상 선택</span>
          <input
            type="file"
            accept="video/*,.mp4,.webm,.mov"
            disabled={active}
            onChange={(e) => {
              setFile(e.currentTarget.files?.[0] || null);
              setNote("");
              setWarning("");
            }}
          />
        </label>
      )}
      <p className="small muted">
        영상을 서버로 보내지 않고 이 기기에서 표본만 분석해요. MediaPipe가 사용량과 성능 통계를 Google에 보낼 수
        있어요.
      </p>
      {!supported ? (
        <p>이 브라우저에서는 영상 분석을 사용할 수 없어요. 최신 Safari나 Chrome에서 열어 주세요.</p>
      ) : active ? (
        <div className="row">
          <progress max={100} value={progress} aria-label="영상 분석 진행률" />
          <span>{progress ? progress + "%" : "모델 준비 중"}</span>
          <button
            className="btn small ghost"
            onClick={() => {
              running.current?.abort();
              running.current = null;
              setProgress(null);
              setNote("분석을 취소했어요.");
            }}
          >
            분석 취소
          </button>
        </div>
      ) : (
        <button className="btn small" onClick={() => void start()} disabled={!media && !file}>
          {media ? "기기 녹화 분석하기" : "선택한 영상 분석하기"}
        </button>
      )}
      <div role="status" className="small">
        {warning} {note}
      </div>
    </div>
  );
}

export function LiveVisual({ app, rec }: { app: AppApi; rec: SessionRecord }) {
  const video = rec.video?.mime.startsWith("video/") ? rec.video.key : undefined;
  if (!video && !rec.visual) return null;
  return (
    <section className="card">
      <h2>시선과 몸짓</h2>
      {video && (
        <details>
          <summary>저장한 녹화로 다시 분석</summary>
          <p className="small">
            분석이 끝나면 이 카드에 녹화 표본을 표시해요. 연습 당시의 영역별 점수는 그대로예요.
          </p>
          <Analyze
            media={video}
            onResult={(visual) =>
              app.update((d) => ({
                ...d,
                sessions: d.sessions.map((x) => (x.id === rec.id ? { ...x, visual } : x)),
              }))
            }
          />
        </details>
      )}
      {rec.visual ? (
        <Observation v={rec.visual} />
      ) : (
        <p className="muted small">측정 불가 · 이 녹화를 분석해 볼 수 있어요.</p>
      )}
    </section>
  );
}

export function VideoLibrary({ app }: { app: AppApi }) {
  const reports = app.data.visualReports || [];
  const [error, setError] = useState("");
  return (
    <section className="card">
      <h2>영상 파일 분석</h2>
      <p className="small">
        얼굴 방향·시선·미소·자세·손동작을 확인해요. 원본 파일은 저장하지 않아요. 분석 결과만 기기에 남고 연습
        횟수에는 포함되지 않아요.
      </p>
      <Analyze
        onResult={(visual) => {
          const row = { id: "visual-" + Date.now().toString(36), date: app.today, visual };
          app.update((d) => ({ ...d, visualReports: [row, ...(d.visualReports || [])] }));
        }}
      />
      {error && <p role="alert">{error}</p>}
      {reports.map(({ id, date, visual }, i) => (
        <details key={id} open={i === 0} className="visual-result">
          <summary>
            {date} · 영상 리포트 {reports.length - i} · {visual.durationSec}초
          </summary>
          <Observation v={visual} />
          <div className="row">
            <button
              className="btn small"
              onClick={() => download(visualReportBlob(date, visual), "visual-" + date + ".json")}
            >
              영상 리포트 내려받기
            </button>
            <SaveButton
              label="영상 리포트를 Drive에 저장"
              sessionId={id}
              notice="날짜와 영상 분석 수치가 포함돼요."
              getFiles={async () => [visualReportBlob(date, visual)]}
            />
            <button
              className="btn small ghost"
              onClick={async () => {
                if (!confirm("기기의 영상 분석 결과와 대기 전송을 지울까요? Drive 파일은 유지돼요.")) return;
                try {
                  await cancelSources([id], true);
                  app.update((d) => ({ ...d, visualReports: d.visualReports?.filter((x) => x.id !== id) }));
                } catch {
                  setError("기기 저장소를 확인한 뒤 다시 시도해 주세요.");
                }
              }}
            >
              분석 결과 지우기
            </button>
          </div>
        </details>
      ))}
    </section>
  );
}
