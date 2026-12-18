import { useState } from "react";
import { skies } from "../lib/collection.ts";
import type { Sky } from "../lib/events.ts";
import { notificationPermission } from "../lib/reminder.ts";
import Mascot, { LABEL } from "../components/Mascot.tsx";
import { forHome } from "../lib/wardrobe.ts";
import { practiceDays, stageFor } from "../lib/habit.ts";
import { OUTFIT_LABELS } from "../lib/mascotKeys.ts";
import { EMOTIONS, type Emotion } from "../lib/types.ts";
import type { AppApi } from "../App.tsx";
import { exportJson, load, wipe, type Settings as S } from "../lib/store.ts";
import DrivePanel from "../components/DrivePanel.tsx";
import { resetDrive } from "../lib/drive.ts";
import { clearVideos } from "../lib/videoStore.ts";
import ServerVoice from "../components/ServerVoice.tsx";
import { forgetVoice } from "../lib/voice.ts";
import { onPages } from "../lib/deployment.ts";
import { BANMAL_EVENT, changeSpeech, speechMode, type SpeechMode } from "../lib/relationship.ts";

export default function Settings({ app }: { app: AppApi }) {
  const { data, update, go } = app;
  // 미리보기만 바꾼다. 저장하거나 연습 중 감정을 덮어쓰지 않는다.
  const [preview, setPreview] = useState<Emotion>("idle");
  const [eraseError, setEraseError] = useState("");
  const s = data.settings;
  const stage = stageFor(data.habit.affinity);
  const homeOutfit = forHome(stage.level, practiceDays(data.sessions).has(app.today));
  const [notification, setNotification] = useState(notificationPermission);
  const allowNotifications = async () => {
    try { setNotification(await Notification.requestPermission() ?? notificationPermission()); }
    catch { setNotification(null); }
  };
  const set = <K extends keyof S>(k: K, v: S[K]) => update((d) => {
    const settings = { ...d.settings, [k]: v };
    if (k === "voiceBrowserFallback") settings.deviceVoiceConsent = v ? 1 : undefined;
    if (k === "researchTopic" || k === "talkDate") {
      settings.clearedContext = { ...settings.clearedContext, [k]: !String(v).trim() };
    }
    return { ...d, settings };
  });
  const sw = (k: keyof S, label: string, note?: string) => (
    <>
      <label className="switch">
        <input type="checkbox" aria-describedby={note ? "note-" + k : undefined}
          checked={!!s[k]} onChange={(e) => set(k, e.target.checked as never)} />
        <span>{label}</span>
      </label>
      {note && <p className="muted small" id={"note-" + k}>{note}</p>}
    </>
  );
  return (
    <>
      <header className="top">
        <button className="btn ghost" onClick={() => go({ name: "home" })}>
          홈
        </button>
        <h1>설정</h1>
        <span />
      </header>
      <section className="plain">
        <label className="field">
          <span>부를 이름</span>
          <input value={s.name} onChange={(e) => set("name", e.target.value.slice(0, 10))} />
        </label>
        <label className="field">
          <span>요즘 연구 주제 (용순이가 대화에 섞어요 · 비우면 안 꺼내요)</span>
          <input value={s.researchTopic} onChange={(e) => set("researchTopic", e.target.value.slice(0, 30))} placeholder="예: Nd 계면 산화" />
        </label>
        <label className="field">
          <span>다음 발표일</span>
          <input type="date" value={s.talkDate} onChange={(e) => set("talkDate", e.target.value)} />
        </label>
        <div className="row">
          <label className="field">
            <span>속도 아래 (음절/분)</span>
            <input type="number" inputMode="numeric" value={s.paceMin} onChange={(e) => set("paceMin", +e.target.value)} />
          </label>
          <label className="field">
            <span>속도 위</span>
            <input type="number" inputMode="numeric" value={s.paceMax} onChange={(e) => set("paceMax", +e.target.value)} />
          </label>
        </div>
        <p className="muted small">260–340은 시작값이에요. 내 녹음에 맞춰 바꿔도 돼요.</p>
      </section>
      <section className="plain">
        <h2>개인정보</h2>
        {sw("useCamera", "카메라로 얼굴 방향 재기", "얼굴 방향·시선·미소·자세·손동작은 기기에서 분석해요. 카메라를 켜면 MediaPipe가 사용량과 성능 통계를 Google에 보내요.")}
        {sw("useStt", "받아쓰기 쓰기", "브라우저 음성 인식은 Google·Apple 서버로 보낼 수 있어요. 끄면 속도·군말은 '못 잼'.")}
        {sw("sendFrames", "심층 리뷰에 사진 몇 장 보내기", "질문 순간과 끝의 작은 사진(최대 4장)만. 기본은 꺼짐.")}
      </section>
      <section className="plain">
        <h2>심층 리뷰 엔진</h2>
        <div className="seg">
          {(
            [
              ["off", "끔"],
              ["mock", "모의"],
              ["codex", "Codex"],
              ["claude", "Claude"],
            ] as const
          ).map(([k, l]) => (
            <button key={k} className={s.engine === k ? "on" : ""} aria-pressed={s.engine === k} onClick={() => set("engine", k)}>
              {l}
            </button>
          ))}
        </div>
        <details>
          <summary>고급 · PC 심층 리뷰 연결</summary>
        <label className="field">
          <span>다리 서버 주소 {onPages ? "(선택, HTTPS)" : "(비우면 같은 주소)"}</span>
          <input value={s.bridgeUrl} onChange={(e) => set("bridgeUrl", e.target.value.trim())} placeholder="https://내-PC:8787" />
        </label>
        <p className="muted small">{onPages
          ? "비워 두면 기기에서 연습할 수 있어요. 심층 리뷰에 쓸 서버는 본인이 관리하는 주소만 입력해 주세요."
          : "PC에서 npm run bridge 를 켜 두면 Codex CLI 또는 Claude API로 리뷰를 받아요. 꺼져 있어도 앱은 그대로 돌아요."}</p>
        </details>
      </section>
      <section className="plain">
        <h2>용순이</h2>
        {sw("voiceOn", "용순이 목소리", "인사·리포트·이벤트에서 들려요. 발표 중에는 조용히 들어요.")}
        <label className="field">
          <span>목소리 크기 {Math.round(s.voiceVolume * 100)}</span>
          <input type="range" min={0} max={1} step={0.05} value={s.voiceVolume} onChange={(e) => set("voiceVolume", +e.target.value)} />
        </label>
        <ServerVoice settings={s} />
        {sw("voiceBrowserFallback", "목소리 서버가 안 되면 기기 기본 음성으로", "기기 음성은 하은과 달라요. 기본은 자막이며 하은 미리듣기는 기기 음성으로 바뀌지 않아요.")}
        {sw("remindOn", "용순이가 불러 주기", "하루 한 번 이하 · 오늘 연습하면 안 불러요.")}
        <label className="field">
          <span>부르는 시각 (이 시각 이후)</span>
          <select value={s.remindHour} onChange={(e) => set("remindHour", +e.target.value)}>
            {Array.from({ length: 24 }, (_, h) => (
              <option key={h} value={h}>
                {h}시
              </option>
            ))}
          </select>
        </label>
        <p className="muted small">
          {notification === null
            ? "이 브라우저는 알림을 못 띄워요. 앱을 열면 용순이가 말풍선으로 불러요."
            : notification === "granted"
              ? "알림 허용됨 · 앱이 완전히 꺼져 있으면 알림은 못 가요 (푸시 서버 없음). 그때는 다음에 열 때 말풍선으로 불러요."
              : "알림이 꺼져 있어요. 앱을 열면 말풍선으로 불러요."}
        </p>
        {notification === "default" && (
          <button className="btn small" onClick={allowNotifications}>
            알림 허용하기
          </button>
        )}
        {sw("saveVideo", "연습 영상·녹음을 이 기기에 저장", "기기 안에만 둬요 (오래된 것부터 600 MB 까지). 피드백을 받으려면 기록에서 직접 보내요.")}
        <label className="field">
          <span>용순이의 말투</span>
          <select value={speechMode(data)} onChange={(e) => {
            const mode = e.target.value as SpeechMode;
            update((d) => changeSpeech(d, mode));
          }}>
            <option value="polite">계속 존댓말</option>
            {!data.seenEvents[BANMAL_EVENT] && <option value="ask">한 번 물어보기</option>}
            <option value="casual">4단계부터 반말</option>
          </select>
        </label>
        <p className="muted small">‘한 번 물어보기’를 고르면 가까워졌을 때 말투를 물어봐요. 허용할 때까지 존댓말을 써요. 어떤 선택을 해도 점수는 같아요.</p>
        {speechMode(data) === "casual" && sw("allowVocative", "5단계부터 이름에 ‘아·야’ 붙이기")}
        <label className="switch">
          <input type="checkbox" checked={s.rememberPractice!==false} onChange={e=>{
            const remember=e.target.checked;
            update(d=>({...d,settings:{...d.settings,rememberPractice:remember},
              openingMemory: remember ? d.openingMemory : undefined}));
          }}/>
          <span>첫 문장 방식과 직전 연습 항목을 대사에서 떠올리기</span>
        </label>
        {data.openingMemory && <button className="btn" onClick={() => update((d) => ({ ...d, openingMemory: undefined }))}>지난 도입 방식 잊기</button>}
        {sw("fastTyping", "말풍선 빠르게")}
        {sw("collectMoments", "새 추억 모으기", "꺼도 기록에 모아 둔 추억은 다시 볼 수 있어요.")}
        <label className="field">
          <span>오늘의 날씨 (선택)</span>
          <select aria-label="오늘의 날씨" value={s.skyToday?.date === app.today ? s.skyToday.value : ""}
            onChange={e => set("skyToday", e.target.value ? {date:app.today, value:e.target.value as Sky} : undefined)}>
            <option value="">선택 안 함</option>
            {Object.entries(skies).map(([k, label]) => <option key={k} value={k}>{label}</option>)}
          </select>
        </label>
        <p className="muted small">위치를 수집하지 않아요. 선택한 날씨는 이 기기에서 오늘만 사용해요.</p>
        <div className="outfit-preview">
          <Mascot outfit={homeOutfit} emotion={preview} size={144} reduced={app.reduced} />
          <div className="outfit-controls">
            <strong>홈 의상 · {OUTFIT_LABELS[homeOutfit]}</strong>
            <p className="muted small">{stage.name} 단계예요. 친해진 정도와 연습 상황에 따라 옷이 바뀌어요. 발표 중에는 그대로예요.</p>
            <label className="field">
              <span>표정 미리보기</span>
              <select value={preview} onChange={e => setPreview(e.target.value as Emotion)}>
                {EMOTIONS.map(k => <option key={k} value={k}>{LABEL[k]}</option>)}
              </select>
            </label>
          </div>
        </div>
        {sw("mascotHidden", "연습 중 용순이 숨기기")}
        {!s.mascotHidden && (
          <div className="seg" role="group" aria-label="연습 중 용순이 크기">
            {([["s", "작게"], ["m", "보통"], ["l", "크게"]] as const).map(([k, label]) => (
              <button key={k} className={s.mascotSize === k ? "on" : ""} aria-pressed={s.mascotSize === k}
                onClick={() => set("mascotSize", k)}>{label}</button>
            ))}
          </div>
        )}
        <div className="seg">
          {(
            [
              ["system", "기기 설정 따름"],
              ["on", "움직임 줄이기"],
              ["off", "움직임 켜기"],
            ] as const
          ).map(([k, l]) => (
            <button key={k} className={s.reduceMotion === k ? "on" : ""} aria-pressed={s.reduceMotion === k} onClick={() => set("reduceMotion", k)}>
              {l}
            </button>
          ))}
        </div>
      </section>
      <DrivePanel app={app} />
      <section className="plain">
        <h2>내 데이터</h2>
        {eraseError && <p role="alert">{eraseError}</p>}
        <div className="row">
          <button
            className="btn"
            onClick={() => {
              const a = document.createElement("a");
              a.href = URL.createObjectURL(new Blob([exportJson(data)], { type: "application/json" }));
              a.download = "rehearsal-lab-backup.json";
              a.click();
              setTimeout(() => URL.revokeObjectURL(a.href), 30000);
            }}
          >
            내보내기
          </button>
          <button
            className="btn danger"
            onClick={async () => {
              if (!confirm("이 기기의 기록·녹음·대본·설정·대기 작업을 지울까요? Drive 사본은 남고, 기기 삭제는 되돌릴 수 없어요.")) return;
              forgetVoice();
              const results = await Promise.all([resetDrive(), clearVideos()].map(task => task.then(() => true, () => false)));
              let failed = results.includes(false);
              try {
                for (const rec of data.sessions) sessionStorage.removeItem("frames:" + rec.id);
              } catch { failed = true; }
              try {
                wipe();
                if (failed) update(() => load());
              } catch { failed = true; }
              if (failed) setEraseError("일부 데이터를 지우지 못했어요. 브라우저 설정에서 이 사이트의 데이터를 삭제해 주세요.");
              else location.reload();
            }}
          >
            모두 지우기
          </button>
        </div>
      </section>
    </>
  );
}
