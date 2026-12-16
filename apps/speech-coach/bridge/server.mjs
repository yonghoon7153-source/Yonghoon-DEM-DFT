// 다리 서버 — 앱이 보낸 지표·받아쓰기(·선택한 사진 몇 장)를 Codex CLI 또는 Claude API 로 보내 전문가 리뷰를 받는다.
// 실행: npm run bridge   (환경변수 PORT=8787 · CODEX_MODEL · CLAUDE_MODEL · BRIDGE_TOKEN 선택)
// 개인정보: 받은 내용을 로그에 남기지 않는다 · 사진은 임시 폴더에 쓰고 응답 뒤 지운다 · codex 는 --ephemeral.
// 못 하는 것: 원본 영상·음성 분석 (앱이 보내지 않는다) · 여러 사용자 · 인증 없는 공개 배포 (집 PC 전용).

import http from "node:http";
import { spawn } from "node:child_process";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { synthesize, voiceConfigured, resolveVoice } from "./voice.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const PORT = +(process.env.PORT ?? 8787);
const TOKEN = process.env.BRIDGE_TOKEN ?? "";
const SCHEMA = JSON.parse(await readFile(join(here, "review.schema.json"), "utf8"));
const TIMEOUT = 120_000;

export function buildPrompt(b) {
  const p = b.persona ?? {};
  return [
    `당신은 발표를 듣는 '${p.name ?? "전문가"}'입니다. 역할: ${p.role ?? ""}. 말투: ${p.style ?? ""}.`,
    "발표자는 황화물 고체전해질 계산 연구를 하는 대학원생이고, 이 리뷰는 개인 연습용입니다.",
    "아래 지표는 앱이 기기에서 잰 대리 지표입니다 (시선 = 얼굴이 카메라 쪽을 향한 비율 · 속도 = 받아쓰기 음절 수).",
    "지표에 없는 것을 단정하지 말고, 확인하지 못한 것은 could_not_check 에 적으세요. 총점은 내지 마세요.",
    "지적마다 근거(evidence)에 받아쓰기 인용이나 지표 값을 쓰고, fix 는 다음 연습에서 바로 할 수 있는 한 문장으로.",
    "critique_id 는 D-PACE, D-FILLER, D-PAUSE, D-VOLUME, D-MONO, N-GAZE, C-NOVELTY, C-WHY-THIS, C-DUPLICATE, C-TITLE, C-CONDITION, C-TRUST, C-STORY, C-OVERCLAIM, C-KEYWORD, C-HOOK, Q-LEN, Q-FILLER 중 하나 (없으면 빈 문자열).",
    "한국어 해요체로 답하세요.",
    "",
    "## 지표",
    JSON.stringify(b.summary ?? {}, null, 1),
    "## 규칙 기반 지적",
    JSON.stringify(b.findings ?? [], null, 1),
    "## 받아쓰기",
    String(b.transcript ?? "").slice(0, 12000) || "(없음)",
    "## 질문과 답",
    JSON.stringify(b.qa ?? [], null, 1),
  ].join("\n");
}

export function mockReview(b) {
  const f = (b.findings ?? [])[0];
  return {
    engine: "mock",
    summary: "모의 리뷰예요. 다리 서버 연결과 화면 흐름만 확인합니다.",
    strengths: ["끝까지 이어서 말했어요."],
    issues: f ? [{ severity: f.severity, title: f.note, evidence: "앱 지표", fix: "다음 연습에서 이 항목 하나만 의식해 보세요.", critique_id: f.id }] : [],
    expected_questions: ["이 연구의 차별점이 아이디어 쪽에서 뭐예요?"],
    next_goal: "첫 1분 안에 결론 한 문장.",
    could_not_check: ["모의 엔진이라 내용은 보지 않았어요."],
  };
}

function run(cmd, args, input, cwd) {
  return new Promise((res, rej) => {
    const p = spawn(cmd, args, { cwd, stdio: ["pipe", "pipe", "pipe"] });
    let err = "";
    const t = setTimeout(() => (p.kill("SIGKILL"), rej(new Error("시간 초과 120초"))), TIMEOUT);
    p.stderr.on("data", (d) => (err += d).length > 4000 && (err = err.slice(-4000)));
    p.on("error", (e) => (clearTimeout(t), rej(e)));
    p.on("close", (code) => (clearTimeout(t), code === 0 ? res() : rej(new Error(`종료 코드 ${code}: ${err.slice(-300)}`))));
    p.stdin.end(input);
  });
}

async function codexReview(b) {
  const dir = await mkdtemp(join(tmpdir(), "rehearsal-"));
  try {
    const args = ["exec", "--skip-git-repo-check", "--ephemeral", "-s", "read-only"];
    if (process.env.CODEX_MODEL) args.push("-m", process.env.CODEX_MODEL);
    let i = 0;
    for (const f of (b.frames ?? []).slice(0, 4)) {
      const m = /^data:image\/jpeg;base64,(.+)$/.exec(f);
      if (!m) continue;
      const fp = join(dir, `frame${i++}.jpg`);
      await writeFile(fp, Buffer.from(m[1], "base64"));
      args.push("-i", fp);
    }
    await writeFile(join(dir, "schema.json"), JSON.stringify(SCHEMA));
    args.push("--output-schema", join(dir, "schema.json"), "-o", join(dir, "out.json"), "-");
    await run("codex", args, buildPrompt(b) + (i ? `\n\n첨부 사진 ${i}장은 질문 순간·끝의 발표자 모습입니다. 자세·표정만 보세요.` : ""), dir);
    const out = JSON.parse(await readFile(join(dir, "out.json"), "utf8"));
    return { engine: `codex${process.env.CODEX_MODEL ? ` (${process.env.CODEX_MODEL})` : ""}`, ...out };
  } finally {
    await rm(dir, { recursive: true, force: true }); // 사진·결과 즉시 삭제
  }
}

async function claudeReview(b) {
  const { default: Anthropic } = await import("@anthropic-ai/sdk");
  const client = new Anthropic(); // ant auth login 또는 ANTHROPIC_API_KEY
  const model = process.env.CLAUDE_MODEL ?? "claude-opus-5-5";
  const content = [];
  for (const f of (b.frames ?? []).slice(0, 4)) {
    const m = /^data:image\/jpeg;base64,(.+)$/.exec(f);
    if (m) content.push({ type: "image", source: { type: "base64", media_type: "image/jpeg", data: m[1] } });
  }
  content.push({ type: "text", text: buildPrompt(b) });
  const msg = await client.beta.messages.create({
    model,
    max_tokens: 8000,
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    output_config: { effort: "medium", format: { type: "json_schema", schema: SCHEMA } },
    messages: [{ role: "user", content }],
  });
  if (msg.stop_reason === "refusal") throw new Error("모델이 이 요청을 거절했어요");
  const text = msg.content.find((c) => c.type === "text")?.text ?? "{}";
  return { engine: `claude (${msg.model})`, ...JSON.parse(text) };
}

function send(res, code, body) {
  res.writeHead(code, { "content-type": "application/json; charset=utf-8", "access-control-allow-origin": "*", "access-control-allow-headers": "content-type, authorization" });
  res.end(JSON.stringify(body));
}

const server = http.createServer(async (req, res) => {
  if (req.method === "OPTIONS") return send(res, 204, {});
  if (TOKEN && req.headers.authorization !== `Bearer ${TOKEN}`) return send(res, 401, { error: "토큰" });
  if (req.url === "/api/health") return send(res, 200, { ok: true, voice: voiceConfigured() });
  if (req.url === "/api/voice/health") {
    if (!voiceConfigured()) return send(res, 200, { ok: false, reason: "TYPECAST_API_KEY 없음" });
    try {
      const v = await resolveVoice();
      return send(res, 200, { ok: true, name: v.name, model: v.model, emotions: v.emotions });
    } catch (e) {
      return send(res, 200, { ok: false, reason: e.message });
    }
  }
  if (req.url === "/api/voice" && req.method === "POST") {
    let raw = "";
    for await (const c of req) raw += c;
    try {
      const b = JSON.parse(raw);
      if (typeof b.text !== "string" || b.text.length > 2400) return send(res, 400, { error: "text" });
      const r = await synthesize(b.text, b.emotion, b.stage);
      res.writeHead(200, { "content-type": "audio/mpeg", "x-cache": r.cached ? "hit" : "miss", "access-control-allow-origin": "*", "access-control-expose-headers": "x-cache" });
      return res.end(r.audio);
    } catch (e) {
      console.error("[bridge] 음성 실패:", e.message);
      return send(res, e.code === "NO_KEY" ? 503 : 502, { error: e.message });
    }
  }
  if (req.url !== "/api/review" || req.method !== "POST") return send(res, 404, { error: "없음" });
  let raw = "";
  for await (const c of req) {
    raw += c;
    if (raw.length > 8_000_000) return send(res, 413, { error: "너무 큼" });
  }
  try {
    const b = JSON.parse(raw);
    const r = b.engine === "codex" ? await codexReview(b) : b.engine === "claude" ? await claudeReview(b) : mockReview(b);
    send(res, 200, r);
  } catch (e) {
    console.error("[bridge] 실패:", e.message); // 내용은 찍지 않는다
    send(res, 502, { error: e.message });
  }
});

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  server.listen(PORT, "0.0.0.0", () => console.log(`[bridge] http://0.0.0.0:${PORT} (codex · claude · mock)`));
}
