import {useGuard,useOptionalGuard} from "./TouchSafety.tsx";
import { useEffect, useState } from "react";
import type { AppApi } from "../App.tsx";
import {
  controlJob,
  getItem,
  login,
  logout,
  prepareGoogle,
  queueFiles,
  readConfig,
  refresh,
  trashItem,
  useDrive,
} from "../lib/drive.ts";
import {
  download,
  kindLabel,
  MAX_SCRIPT,
  messageFor,
  pauseMessage,
  readReport,
  reportBlob,
  scriptBlob,
  type DriveItem,
  type Task,
} from "../lib/driveFiles.ts";
import { getClips } from "../lib/videoStore.ts";
import type { SessionRecord } from "../lib/types.ts";
import { stopVoice } from "../lib/voice.ts";

function size(n: number) {
  return n < 1048576 ? Math.ceil(n / 1024) + " KiB" : (n / 1048576).toFixed(1) + " MiB";
}
function progress(t: Task) {
  const p = t.progress;
  switch (p.state) {
    case "queued":
      return "전송 대기";
    case "uploading":
      return "전송 중 " + Math.floor((p.confirmedBytes * 100) / t.source.bytes) + "%";
    case "retry":
      return navigator.onLine === false ? "오프라인 대기" : "연결 재시도 대기";
    case "paused":
      return pauseMessage[p.reason];
    case "saved":
      return "저장 확인됨";
    case "cancelled":
      return "취소됨";
  }
}
function Queue({ tasks }: { tasks: Task[] }) {
  const ask=useGuard();
  return (
    <ul className="cloud-items">
      {tasks.map((t) => (
        <li key={t.id}>
          <span>
            {kindLabel[t.kind]}
            {t.part ? " " + (t.part + 1) : ""} · {size(t.source.bytes)}
          </span>
          <span className="small">{progress(t)}</span>
          <div className="row">
            {(t.progress.state === "paused" || t.progress.state === "retry") && (
              <button className="btn small" onClick={() => ask({title:"전송을 재개할까요?",high:true,detail:"Drive로 다시 보내요. 원본은 유지되고 저장된 사본은 직접 지워야 해요.",action:"다시 전송",apply:()=>void controlJob(t,true)})}>
                다시 시도
              </button>
            )}
            <button className="btn small ghost" onClick={() => ask({title:"전송 대기를 취소할까요?",high:true,detail:"기기 파일은 유지돼요. 대기 취소를 되돌리려면 새로 저장을 요청해야 해요.",action:"대기 취소",apply:()=>void controlJob(t)})}>
              대기 취소
            </button>
          </div>
        </li>
      ))}
    </ul>
  );
}
export function SaveButton({
  getFiles,
  sessionId,
  label,
  notice,
  version,
}: {
  version?: string;
  getFiles: () => Promise<Blob[]>;
  sessionId?: string;
  label: string;
  notice: string;
}) {
  const ask=useOptionalGuard();
  const { connected, tasks, account } = useDrive();
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");
  const [last, setLast] = useState<{ ids: string[]; version?: string }>();
  useEffect(() => {
    if (!connected) {
      setLast(undefined);
      setNote("");
    }
  }, [connected]);
  if (!connected || !account) return null;
  const save = async () => {
    if (busy) return;
    setBusy(true);
    setNote("");
    setLast(undefined);
    try {
      const files = await getFiles();
      if (!files.length) {
        setNote(pauseMessage.missingLocal);
        return;
      }
      const bytes = files.reduce((n, f) => n + f.size, 0);
      const detail=account.label+"의 Drive에 "+files.length+"개 파일("+size(bytes)+")을 저장해요. "+notice+
        " 연결이 끊기면 같은 계정에서 다시 시도해요. 원본은 남고 사본은 직접 지워야 해요.";
      const approved=ask ? await new Promise<boolean>(resolve=>ask({title:"Drive에 저장할까요?",detail,
        high:true,action:"저장",apply:()=>resolve(true),cancel:()=>resolve(false)})) : window.confirm(detail);
      if(!approved)return;
      setLast({ ids: await queueFiles(files, account.generation, sessionId), version });
    } catch (e) {
      setNote(messageFor(e));
    } finally {
      setBusy(false);
    }
  };
  const related = last?.version === version ? tasks.filter((t) => last?.ids.includes(t.id)) : [];
  return (
    <div className="save-action">
      <button className="btn small" disabled={busy} onClick={() => void save()}>
        {busy ? "파일 확인 중" : label}
      </button>
      <span className="small" role="status">
        {note || related.map(progress).join(" · ")}
      </span>
    </div>
  );
}
export function ScriptPad({ app, beginOpen, inSettings }: { app: AppApi; beginOpen?: boolean; inSettings?: boolean }) {
  const { connected } = useDrive();
  const text = app.data.draft || "";
  return (
    <details className="script-pad" open={beginOpen}>
      <summary>발표 대본{text.trim() ? " · " + text.length + "자" : " 작성하기"}</summary>
      {!text.trim() && <p className="muted small">대본 없이도 시작할 수 있어요. 막막하면 결론, 이유, 예시를 한 줄씩 써 보세요.</p>}
      <label className="field">
        <span>내 대본</span>
        <textarea
          rows={5}
          maxLength={MAX_SCRIPT}
          value={text}
          onChange={(e) => {
            const draft = e.target.value;
            app.update((d) => ({ ...d, draft }));
          }}
          placeholder="첫 문장부터 적어 보세요."
        />
      </label>
      <p className="muted small">
        이 기기에서 이어 쓸 수 있어요.{" "}
        {connected ? "저장 버튼을 눌러야 Drive에 올라가요." : inSettings ? "위에서 Drive를 연결할 수 있어요." : "Drive 연결과 불러오기는 설정에서 할 수 있어요."}
      </p>
      {text.trim() && (
        <div className="row">
          <button className="btn small" onClick={() => download(scriptBlob(text), "script.txt")}>
            대본 내려받기
          </button>
          <SaveButton
            version={text}
            label="대본을 Drive에 저장"
            notice="대본 전체가 포함돼요."
            getFiles={async () => [scriptBlob(text)]}
          />
        </div>
      )}
    </details>
  );
}
export function ReportFiles({ rec }: { rec: SessionRecord }) {
  const { connected } = useDrive();
  return (
    <details>
      <summary>리포트 저장 · Google Drive</summary>
      <p className="muted small">
        측정 수치와 코칭 메모를 저장해요. 받아쓰기와 질문 응답은 리포트 파일에서 제외돼요.
      </p>
      <div className="row">
        <button className="btn small" onClick={() => download(reportBlob(rec), `report-${rec.date}.json`)}>
          리포트 내려받기
        </button>
        <SaveButton
          version={JSON.stringify(rec.visual)}
          label="리포트를 Drive에 저장"
          sessionId={rec.id}
          notice="날짜·수치·피드백이 포함돼요."
          getFiles={async () => [reportBlob(rec)]}
        />
        {rec.deep?.script?.length ? (
          <SaveButton
            label="추천 대본을 Drive에 저장"
            sessionId={rec.id}
            notice="추천 대본 전문이 포함돼요."
            getFiles={async () => [scriptBlob(rec.deep!.script.join("\n"))]}
          />
        ) : null}
        {rec.video && (
          <SaveButton
            label={(rec.video.mime.startsWith("audio") ? "녹음을" : "녹화를") + " Drive에 저장"}
            sessionId={rec.video.key}
            notice={`원본 파일 ${rec.video.parts || 1}개에 얼굴 또는 목소리가 포함될 수 있어요.`}
            getFiles={() => getClips(rec.video!.key)}
          />
        )}
      </div>
      {!connected && (
        <p className="muted small">기기 저장을 유지해요. Drive 연결과 불러오기는 설정에서 할 수 있어요.</p>
      )}
    </details>
  );
}

function CloudPreview({ item, blob, app, close }: { item: DriveItem; blob: Blob; app: AppApi; close: () => void }) {
  const ask=useGuard();
  const [url, setUrl] = useState("");
  const [lines, setLines] = useState<string[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    let alive = true;
    const u = URL.createObjectURL(blob);
    setUrl(u);
    if (item.kind === "script" || item.kind === "report") {
      const get = item.kind === "script" ? blob.text().then((t) => [t]) : readReport(blob);
      void get
        .then((l) => {
          if (alive) setLines(l);
        })
        .catch(() => {
          if (alive) setError("문서 형식을 확인해 주세요.");
        });
    }
    return () => {
      alive = false;
      URL.revokeObjectURL(u);
    };
  }, [blob, item]);
  const mediaProps = {
    src: url,
    controls: true,
    onPlay: stopVoice,
    onError: () => setError("기기에서 재생하기 어려워요. 내려받아 재생해 주세요."),
  };
  return (
    <div className="drive-preview">
      {url && item.kind === "video" && <video playsInline {...mediaProps} />}
      {url && item.kind === "audio" && <audio {...mediaProps} />}
      {lines.length > 0 && (
        <div className="document-view" tabIndex={0}>
          {lines.map((s, i) => (
            <p key={i}>{s}</p>
          ))}
        </div>
      )}
      {error && <p role="status">{error}</p>}
      <div className="row">
        {item.kind === "script" && lines[0] && lines[0].length <= MAX_SCRIPT && (
          <button
            className="btn small"
            onClick={() => {
              ask({title:"기기 대본을 교체할까요?",high:true,detail:"기존 대본은 덮어쓰면 복구할 수 없어요. Drive 원본은 남아요.",action:"불러오기",apply:()=>{
              app.update((d) => ({ ...d, draft: lines[0] }));
              close();}});
            }}
          >
            내 대본으로 불러오기
          </button>
        )}
        <button className="btn small" onClick={() => download(blob, item.filename)}>
          파일 내려받기
        </button>
        <button className="btn small ghost" onClick={close}>
          닫기
        </button>
      </div>
    </div>
  );
}

function Library({ app }: { app: AppApi }) {
  const ask=useGuard();
  const { items, space, tasks, account } = useDrive();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [preview, setPreview] = useState<{ item: DriveItem; blob: Blob } | null>(null);
  const pending = tasks.filter((t) => !["saved", "cancelled"].includes(t.progress.state));
  const open = async (item: DriveItem) => {
    setBusy(true);
    setError("");
    setPreview(null);
    try {
      setPreview({ item, blob: await getItem(item) });
    } catch (e) {
      setError(messageFor(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <>
      <p className="small">
        {account?.label} · {space}
      </p>
      <div className="row">
        <button className="btn small" disabled={busy} onClick={() => void refresh()}>
          목록 새로고침
        </button>
        <button
          className="btn small"
          onClick={()=>ask({title:"로그아웃할까요?",high:true,detail:"파일은 남고 대기 작업은 같은 계정으로 다시 연결하면 재개돼요.",action:"로그아웃",apply:()=>logout(false,"로그아웃했어요.")})}
        >
          로그아웃
        </button>
        <button
          className="btn small ghost"
          onClick={() => {
            ask({title:"Drive 연결을 해제할까요?",high:true,detail:"Google에 권한 철회를 요청해요. 저장한 파일은 남고 다시 연결하려면 권한을 허용해야 해요.",action:"연결 해제",apply:()=>
              logout(true, "연결을 끊었어요. 권한 철회 여부는 Google 계정의 서드 파티 연결에서 확인해 주세요.")});
          }}
        >
          연결 해제
        </button>
      </div>
      {pending.length > 0 && (
        <>
          <h3>전송 대기</h3>
          <Queue tasks={pending} />
        </>
      )}
      <h3>저장 파일 · {items.length}개</h3>
      <p role="status" className="small">
        {busy ? "파일을 확인하고 있어요." : error}
      </p>
      <ul className="cloud-items">
        {items.map((item) => (
          <li key={item.fileId}>
            <strong>
              {kindLabel[item.kind]} · {size(item.bytes)}
              <span className="drive-filename">{item.filename}</span>
            </strong>
            <span className="muted small">
              {item.created ? new Date(item.created).toLocaleString("ko-KR") : ""} · {item.uploadId.slice(0, 6)}
            </span>
            <div className="row">
              <button className="btn small" disabled={busy} onClick={() => void open(item)}>
                불러오기
              </button>
              <button
                className="btn small ghost"
                disabled={busy}
                onClick={()=>ask({title:kindLabel[item.kind]+" 파일을 휴지통으로 옮길까요?",high:true,
                  detail:"기기 파일은 유지돼요. Drive 휴지통을 비우기 전까지 복원할 수 있어요.",action:"휴지통 이동",apply:async()=>{
                  setBusy(true);
                  setError("");
                  setPreview(null);
                  try {
                    await trashItem(item);
                  } finally {
                    setBusy(false);
                  }
                }})}
              >
                Drive 휴지통으로 이동
              </button>
            </div>
            {preview?.item.fileId === item.fileId && (
              <CloudPreview {...preview} app={app} close={() => setPreview(null)} />
            )}
          </li>
        ))}
      </ul>
    </>
  );
}
export default function DrivePanel({ app }: { app: AppApi }) {
  const ask=useGuard();
  const { config, busy, note, connected } = useDrive();
  useEffect(() => {
    if (config === "unknown") void readConfig();
  }, [config]);
  return (
    <section className="plain drive-panel">
      <h2>Google Drive</h2>
      <p className="small muted">
        기기 저장이 기본이에요. 연결하면 이 앱에서 만든 파일만 관리해요. 대본은 이곳에서, 리포트와 녹음·녹화는 각
        연습 결과에서 직접 저장해요.
      </p>
      <p role="status" className="small">
        {config === "missing"
          ? "Google 웹 클라이언트 ID 미등록 · 기기 저장만 사용 가능"
          : config === "loading"
            ? "연결 설정 확인 중"
            : note}
      </p>
      {connected ? (
        <Library app={app} />
      ) : config === "available" || config === "ready" ? (
        <button
          className="btn small"
          disabled={busy}
          onClick={() => void (config === "ready" ? login() : prepareGoogle())}
        >
          {busy ? "연결 준비 중" : config === "ready" ? "Google 계정 선택" : "Drive 연결 준비"}
        </button>
      ) : (
        <button className="btn small" disabled={config === "loading"} onClick={() => void readConfig()}>
          Drive 설정 다시 확인
        </button>
      )}
      <ScriptPad app={app} inSettings />
    </section>
  );
}
