// 밤 준비 — PC 에서 하루 한 번 (예: cron 23:30 · Windows 작업 스케줄러) 돌린다. 앱(폰)은 꺼져 있어도 된다.
//   node --env-file-if-exists=bridge/.env.local tools/nightly.mjs            (엔진: NIGHTLY_ENGINE=codex|claude|mock · 기본 mock)
//   WORK_REPO=<작업 저장소 경로>  → 최근 24시간 커밋 제목에서 내일 주제를 권고한다 (커밋 제목은 이 PC 밖으로 codex/claude 엔진일 때만 나간다)
// 하는 일: ① bridge/.loop/videos/*.json 중 피드백 없는 연습 → 엔진 리뷰 → bridge/.loop/feedback/<id>.json
//          ② 내일 준비 (주제 권고 · 예상 질문 3 · 1분 요약 미션) → bridge/.loop/prep.json   (앱이 /api/prep · /api/feedback 으로 가져간다)
// 못 하는 것: 영상 화면(몸짓·표정)을 보는 분석 — Codex 에 넘기는 것은 받아쓰기·지표·질문답이다 (영상 파일은 PC 에 보관만).
//             스스로 예약 실행 — 예약은 OS(cron·작업 스케줄러)에 맡긴다.
import { readdir, readFile, writeFile, mkdir } from "node:fs/promises";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
import { LOOP, mockReview, codexReview, claudeReview } from "../bridge/server.mjs";

const ENGINE = process.env.NIGHTLY_ENGINE ?? "mock";
const KNOWN = ["MPM", "DEM", "DFT", "REIL", "UMA", "MLIP", "LPSCl", "Li2S", "CEI", "SEI", "NEB", "BVSE"];

export function topicFromCommits(subjects) {
  const count = new Map();
  for (const s of subjects) for (const k of KNOWN) if (s.toLowerCase().includes(k.toLowerCase())) count.set(k, (count.get(k) ?? 0) + 1);
  const best = [...count.entries()].sort((a, b) => b[1] - a[1])[0];
  return best ? { topic: best[0], why: `최근 작업에 ${best[0]} 이야기가 ${best[1]}번 나왔어요.` } : null;
}

export function toFeedback(id, r, engine) {
  const issues = r.issues ?? [];
  const pick = (re) => issues.filter((i) => re.test(i.critique_id ?? "")).map((i) => `${i.title} — ${i.fix}`);
  return {
    sessionId: id,
    engine,
    at: new Date().toISOString(),
    content: pick(/^C-/),
    script: [r.summary, ...(r.strengths ?? [])].filter(Boolean),
    attitude: [...pick(/^(N|D)-/), ...pick(/^Q-/)],
    nextFocus: issues[0]?.critique_id || undefined,
    expected: r.expected_questions ?? [],
    scope: "받아쓰기·지표·질문답 — 영상 화면은 안 봄",
  };
}

async function main() {
  const vids = join(LOOP, "videos");
  const fbDir = join(LOOP, "feedback");
  await mkdir(fbDir, { recursive: true });
  const done = new Set((await readdir(fbDir).catch(() => [])).map((f) => f.replace(/\.json$/, "")));
  const fresh = [];
  for (const f of (await readdir(vids).catch(() => [])).filter((x) => x.endsWith(".json"))) {
    const meta = JSON.parse(await readFile(join(vids, f), "utf8"));
    if (done.has(meta.id)) continue;
    const r = ENGINE === "codex" ? await codexReview(meta) : ENGINE === "claude" ? await claudeReview(meta) : mockReview(meta);
    const fb = toFeedback(meta.id, r, r.engine ?? ENGINE);
    await writeFile(join(fbDir, `${meta.id}.json`), JSON.stringify(fb, null, 1));
    fresh.push(fb);
    console.log(`[nightly] 피드백 ${meta.id} (${fb.engine})`);
  }
  let subjects = [];
  if (process.env.WORK_REPO) {
    try {
      subjects = execFileSync("git", ["-C", process.env.WORK_REPO, "log", "--since=24 hours ago", "--format=%s"], { encoding: "utf8" }).split("\n").filter(Boolean);
    } catch {
      console.log("[nightly] WORK_REPO 를 못 읽었어요 — 주제 권고 없이 갑니다.");
    }
  }
  const t = topicFromCommits(subjects);
  const last = fresh.at(-1);
  const tomorrow = new Date(Date.now() + 864e5 - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
  const prep = {
    date: process.env.PREP_DATE ?? tomorrow,
    source: "nightly",
    topic: t?.topic ?? null,
    why: t?.why ?? (last ? "어제 피드백을 반영했어요." : null),
    questions: (last?.expected ?? []).slice(0, 3),
    summaryMission: t ? `${t.topic} 설명, 1분 안에: 결론 한 문장 → 근거 하나 → 한계 하나.` : "지금 하는 연구를 1분 안에: 결론 한 문장 → 근거 하나 → 한계 하나.",
    recheck: last?.nextFocus ? `어제 짚은 항목(${last.nextFocus}), 오늘 다시 볼게요.` : null,
  };
  await writeFile(join(LOOP, "prep.json"), JSON.stringify(prep, null, 1));
  console.log(`[nightly] 준비 ${prep.date} · 주제 ${prep.topic ?? "(권고 없음)"} · 질문 ${prep.questions.length}개 (모자라면 앱이 채움)`);
}

if (process.argv[1]?.endsWith("nightly.mjs")) await main();
