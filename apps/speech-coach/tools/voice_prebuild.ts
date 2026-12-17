// 고정 대사 음성 미리 만들기 — 다리 서버와 같은 해시 캐시(bridge/.cache/voice)에 넣는다. 같은 대사는 다시 만들지 않는다.
//   npm run voice:prebuild                       # 무엇을 만들지 목록만 (돈 안 씀)
//   npm run voice:prebuild -- --go --limit 2     # 실제 생성 (이번 단계 시험은 1–2줄만)
//   옵션: --name 용훈 (대사 속 {name})
// 고정 대사 = 값 틀 변수({value} 등)가 없는 줄: 인사 · 칭찬(완주) · 격려 · 복귀 · 단계 오름 · 작별 + public/events 의 용순이 줄.
// 못 하는 것: 동적 피드백(값이 들어간 칭찬·지적)은 여기서 안 만든다 — 앱이 필요할 때 다리 서버로 만든다.
import { readFileSync } from "node:fs";
import { DIALOGUE } from "../src/data/yongsuni.ts";
import { say } from "../src/lib/dialogue.ts";
// @ts-ignore — .mjs
import { synthesize, voiceConfigured, resolveVoice, CACHE_DIR } from "../bridge/voice.mjs";

const arg = (k: string, d?: string) => {
  const i = process.argv.indexOf(k);
  return i > 0 ? process.argv[i + 1] : d;
};
const go = process.argv.includes("--go");
// 비교 시험: --voice 하은|하율|tc_… (환경변수 TYPECAST_VOICE_ID 보다 앞선다 · 기본 = 하은)
// 하율 = 12-16 조회로 확인된 API voice_id (이미 만든 캐시를 그대로 쓴다) · 하은 = 이름 조회
const KNOWN_ID: Record<string, string> = { 하율: "tc_65fbe54e2668bc4ddbd8b2a6" };
const pickVoice = arg("--voice");
if (pickVoice) {
  if (/^(tc|uc)_/.test(pickVoice)) process.env.TYPECAST_VOICE_ID = pickVoice;
  else if (KNOWN_ID[pickVoice]) process.env.TYPECAST_VOICE_ID = KNOWN_ID[pickVoice];
  else {
    process.env.TYPECAST_VOICE_ID = "";
    process.env.TYPECAST_VOICE_NAME = pickVoice;
  }
}
const limit = +(arg("--limit", "2") ?? 2);
const name = arg("--name", "용훈")!;
const FIXED = ["greet_first", "greet_0", "greet_2", "greet_4", "greet_8", "comeback_intro", "comeback_done", "praise_effort", "levelup", "farewell"];

const jobs: { text: string; emotion: string; stage: number; why: string }[] = [];
for (const [lv, table] of Object.entries(DIALOGUE)) {
  for (const sit of FIXED) {
    const set = (table as any)[sit];
    if (!set) continue;
    set.lines.forEach((_: string, i: number) => {
      const u = say(sit as any, { stage: +lv, name, banmal: true, allowVocative: true, recent: set.lines.map((__: string, k: number) => `${sit}:${lv}:${k}`).filter((_k: string, k: number) => k !== i) });
      if (u && !/\{\w+\}/.test(u.voice)) jobs.push({ text: u.voice, emotion: u.emotion, stage: +lv, why: `${lv}/${sit}/${i}` });
    });
  }
}
try {
  const idx = JSON.parse(readFileSync(new URL("../public/events/index.json", import.meta.url), "utf8"));
  for (const f of idx.files ?? []) {
    const ev = JSON.parse(readFileSync(new URL(`../public/events/${f}`, import.meta.url), "utf8"));
    if (/dummy/.test(ev.id)) continue; // 더미는 만들지 않는다
    for (const l of ev.lines) if (l.speaker === "yongsuni") jobs.push({ text: (l.voice ?? l.text).replace(/\{name\}/g, name), emotion: l.emotion ?? "idle", stage: ev.conditions?.minStage ?? 1, why: ev.id });
  }
} catch {
  /* 이벤트 없음 */
}
const uniq = [...new Map(jobs.map((j) => [`${j.emotion}|${j.stage}|${j.text}`, j])).values()];
console.log(`고정 대사 ${uniq.length}줄 (글자 ${uniq.reduce((a, j) => a + j.text.length, 0)})`);
if (!go) {
  uniq.slice(0, 8).forEach((j) => console.log(`  ${j.why} [${j.emotion}] ${j.text}`));
  console.log("목록만 봤어요. 만들려면 --go (기본 --limit 2).");
  process.exit(0);
}
if (!voiceConfigured()) {
  console.error("TYPECAST_API_KEY 가 없어요 — bridge/.env.local 또는 셸 환경변수에 넣어 주세요.");
  process.exit(2);
}
if (process.argv.includes("--voices")) {
  // 성인 여성 대안 목록 (생성 없음 · 조회만): 문서의 /v3/voices 필터 gender · age · model
  const r = await fetch("https://api.typecast.ai/v3/voices?model=ssfm-v31&gender=female&age=young_adult", { headers: { "X-API-KEY": process.env.TYPECAST_API_KEY! } });
  const list = r.ok ? await r.json() : [];
  console.log(`성인(young_adult) 여성 · ssfm-v31: ${list.length}개 (HTTP ${r.status})`);
  for (const x of list.slice(0, 20)) console.log(`  ${x.voice_name?.kor ?? x.voice_name?.eng} · ${x.voice_id} · ${x.age} · ${(x.use_cases ?? []).join(",")} · 감정 ${(x.models ?? []).find((m: any) => m.version === "ssfm-v31")?.emotions?.join(",") ?? ""} · 미리듣기 ${x.preview_url ?? "-"}`);
  process.exit(0);
}
const v = await resolveVoice();
console.log(`목소리: ${v.name} (${v.gender}/${v.age}) · voice_id ${v.voiceId} · ${v.why} · 모델 ${v.model} · 감정 ${v.emotions.join(",")}`);
v.candidates.forEach((c: string, i: number) => console.log(`  ${i === 0 ? "고름" : "후보"} ${c}`));
console.log(`캐시 폴더: ${CACHE_DIR}`);
let made = 0;
for (const j of uniq.slice(0, limit)) {
  const r = await synthesize(j.text, j.emotion, j.stage);
  made += r.cached ? 0 : 1;
  const sec = (r.audio.length * 8) / 320000; // mp3 320 kbps (문서) 로 어림
  console.log(`${r.cached ? "캐시" : "생성"} [${r.voice.name}] ${r.file} · ${j.why} · [${j.emotion}] · ${r.audio.length} B · 약 ${sec.toFixed(1)}초 · 글자 ${j.text.length}\n    ${j.text}`);
}
console.log(`새로 만든 것 ${made}줄`);
