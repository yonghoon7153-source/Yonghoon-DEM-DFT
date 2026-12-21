import { test } from "node:test";
import assert from "node:assert/strict";
import { serveSpeech } from "../server/tts.mjs";
import { onRequest as config } from "../functions/api/config.js";
import { bubbleStarts, voiceReason } from "../src/lib/voice.ts";

const origin = "https://demo.example";
const req = (data?: unknown, from = origin, type = "application/json") =>
  new Request(
    origin + "/api/tts",
    data === undefined
      ? {}
      : {
          method: "POST",
          headers: { "Content-Type": type, Origin: from },
          body: JSON.stringify(data),
        },
  );
const env = { TYPECAST_API_KEY: crypto.randomUUID() };
const match = {
  voice_name: { kor: "하은" },
  voice_id: "tc_fixture",
  models: [{ version: "ssfm-v31", emotions: ["normal", "happy"] }],
};

test("설정에는 웹 OAuth 클라이언트 ID만 공개하고 서버 설정은 내보내지 않는다", async () => {
  for (const id of ["", "123-x.apps.googleusercontent.com", "not-an-id"]) {
    const r = config({ request: req(), env: { ...env, GOOGLE_DRIVE_CLIENT_ID: id } });
    assert.deepEqual(await r.json(), { driveClientId: id.startsWith("123-") ? id : null });
    assert.match(r.headers.get("cache-control"), /no-store/);
  }
});
test("서버 미설정, 잘못된 출처와 본문에는 합성 요청이 없다", async () => {
  let calls = 0;
  const mock = () => {
    calls++;
    throw Error("unexpected");
  };
  assert.equal((await serveSpeech(req(), {}, mock)).status, 503);
  for (const [r, code] of [
    [req({ text: "안녕" }, "https://other.example"), 403],
    [req({ text: "안녕" }, ""), 403],
    [req({ text: "a" }, origin, "text/plain"), 415],
    [req({ text: " ".repeat(8500) }), 413],
    [req({ text: "한".repeat(641) }), 413],
    [req({ text: " " }), 400],
    [req({ text: "[[pause 1]]" }), 400],
    [req({ text: "[[voice secret]]" }), 400],
    [req({ text: "본문", stage: 6 }), 400],
    [req({ text: "본문", emotion: "__proto__" }), 400],
    [req({ text: "본문", voice_id: "other" }), 400],
  ] as const) {
    const out = await serveSpeech(r, env, mock);
    assert.equal(out.status, code);
    assert.equal(out.headers.get("access-control-allow-origin"), null);
  }
  assert.equal(calls, 0);
});
test("하은 모델 조회, 감정·쉼·속도 합성과 오디오 전용 응답", async () => {
  const calls: any[] = [];
  const mock = async (url: string, init: RequestInit) => {
    assert.ok(new Headers(init.headers).get("X-API-KEY") === env.TYPECAST_API_KEY);
    calls.push([url, init.body && JSON.parse(String(init.body))]);
    if (url.endsWith("/v3/voices")) return Response.json([{ ...match, voice_name: { kor: "하율" } }, match]);
    return new Response("ID3" + ".".repeat(40), { headers: { "Content-Type": "audio/mpeg" } });
  };
  assert.deepEqual(await (await serveSpeech(req(), env, mock)).json(), {
    ok: true,
    code: "ready",
    voice: "하은",
  });
  const r = await serveSpeech(
    req({ text: "안녕하세요. [[pause 0.25]] 잘하셨어요.", stage: 3, emotion: "praise" }),
    env,
    mock,
  );
  assert.equal(r.status, 200);
  assert.equal(r.headers.get("content-type"), "audio/mpeg");
  assert.match(r.headers.get("cache-control")!, /no-store/);
  assert.equal(calls.length, 2);
  const [url, { segments }] = calls[1];
  assert.ok(url.endsWith("/compose"));
  assert.equal(segments[0].voice_id, "tc_fixture");
  assert.equal(segments[0].prompt.emotion_preset, "happy");
  assert.equal(segments[1].duration_seconds, 0.25);
  assert.equal(segments[2].output.audio_tempo, 1.1);
});
test("동명이인, 타 음성, 제공자 오류는 안전하게 거절한다", async () => {
  for (const [mock, reason] of [
    [() => Response.json([match, match]), "ambiguous"],
    [() => Response.json([{ ...match, voice_name: { kor: "하율" } }]), "voice"],
    [() => new Response(env.TYPECAST_API_KEY, { status: 401 }), "auth"],
    [
      () => {
        throw Error(env.TYPECAST_API_KEY);
      },
      "unreachable",
    ],
  ] as const) {
    const r = await serveSpeech(req(), env, mock);
    const b = await r.text();
    assert.ok(!b.includes(env.TYPECAST_API_KEY));
    assert.equal(JSON.parse(b).code, reason);
    assert.ok(voiceReason(reason).length);
  }
});
test("말풍선은 글자 수로 추정한 경계 근처의 무음 끝에서 바뀐다", () => {
  const times = bubbleStarts(
    ["안녕", "반가워"],
    2000,
    Array.from({ length: 200 }, (_, i) => (i >= 75 && i <= 93 ? 0 : 0.28)),
  );
  assert.equal(times[0], 0);
  assert.ok(times[1] >= 900 && times[1] <= 950);
});

test("Pages가 redirect:error를 지원하지 않아도 조회와 합성은 동작하고 3xx는 따라가지 않는다", async () => {
  for (const redirectAt of ["voices", "synthesis", "none"]) {
    const calls: string[] = [];
    const fetcher = async (url: string, init: RequestInit) => {
      // fetch_redirect_error 플래그가 없는 workerd 동작을 재현한다.
      if (init.redirect !== "manual") throw new TypeError("Invalid redirect value");
      calls.push(url);
      const voices = url.endsWith("/v3/voices");
      if (redirectAt === (voices ? "voices" : "synthesis")) {
        return Response.redirect("https://other.example/ignored", 307);
      }
      if (voices) return Response.json([match]);
      const wav = new Uint8Array(96);
      wav.set(new TextEncoder().encode("RIFF....WAVE"));
      return new Response(wav, { headers: { "Content-Type": "audio/wav" } });
    };
    const r = await serveSpeech(req({ text: "첫 연습이에요." }), env, fetcher);
    if (redirectAt === "none") {
      assert.equal(r.status, 200);
      assert.equal(r.headers.get("Content-Type"), "audio/wav");
      assert.equal((await r.arrayBuffer()).byteLength, 96);
    } else {
      assert.equal(r.status, 503);
      assert.deepEqual(await r.json(), {
        ok: false,
        code: "redirect",
        phase: redirectAt,
        upstreamStatus: 307,
      });
    }
    assert.deepEqual(
      calls,
      ["https://api.typecast.ai/v3/voices", "https://api.typecast.ai/v1/text-to-speech"].slice(
        0,
        redirectAt === "voices" ? 1 : 2,
      ),
    );
  }
});

test("키와 고정 ID의 복사 공백·따옴표만 제거하고 잘못된 설정은 전송 전에 거절한다", async () => {
  let count = 0;
  const fetcher = async (_url: string, init: RequestInit) => {
    count++;
    if (new Headers(init.headers).get("X-API-KEY") !== env.TYPECAST_API_KEY)
      return new Response(null, { status: 401 });
    return Response.json([match]);
  };
  for (const q of ['"', "'", ""]) {
    const result = await serveSpeech(
      req(),
      {
        TYPECAST_API_KEY: "  " + q + env.TYPECAST_API_KEY + q + " \n",
        TYPECAST_VOICE_ID: q + match.voice_id + q,
      },
      fetcher,
    );
    assert.equal(result.status, 200);
  }
  const n = count;
  for (const [key, code] of [
    [' " " ', "unconfigured"],
    ["two words", "key_format"],
    ["abc\nxyz", "key_format"],
  ]) {
    const r = await serveSpeech(req(), { TYPECAST_API_KEY: key }, fetcher);
    assert.equal((await r.json()).code, code);
  }
  assert.equal(count, n);
});

test("Typecast HTTP와 공식 오류 코드만 구분하고 원문·임의 필드·헤더는 공개하지 않는다", async () => {
  for (const [http, providerCode, local, code] of [
    [400, "INVALID_VOICE_ID", 503, "voice"],
    [401, "AUTH_TOKEN_INVALID", 503, "auth"],
    [402, "CREDIT_INSUFFICIENT", 503, "quota"],
    [403, "", 503, "forbidden"],
    [404, "VOICE_NOT_FOUND", 503, "voice"],
    [400, "", 422, "format"],
    [422, "VALIDATION_ERROR", 422, "format"],
    [422, "TEXT_NOT_SYNTHESIZABLE", 422, "text"],
    [429, "RATE_LIMIT_EXCEEDED", 429, "rate"],
    [500, "", 503, "upstream"],
    [502, "", 503, "upstream"],
    [504, "", 503, "timeout"],
  ] as const) {
    const result = await serveSpeech(req({ text: "발표해요" }), env, async (url: string) =>
      url.endsWith("/v3/voices")
        ? Response.json([match])
        : Response.json(
            {
              error_code: providerCode || env.TYPECAST_API_KEY,
              detail: env.TYPECAST_API_KEY,
              message: env.TYPECAST_API_KEY,
            },
            { status: http, headers: { "X-Upstream-Debug": env.TYPECAST_API_KEY } },
          ),
    );
    const b = await result.text();
    assert.ok(!b.includes(env.TYPECAST_API_KEY));
    assert.equal(result.headers.get("X-Upstream-Debug"), null);
    assert.equal(result.headers.get("Content-Type"), "application/json");
    assert.equal(result.status, local);
    assert.deepEqual(JSON.parse(b), {
      ok: false,
      code,
      phase: "synthesis",
      upstreamStatus: http,
      ...(providerCode ? { providerCode } : {}),
    });
    assert.notEqual(voiceReason(code), voiceReason("offline"));
  }
});

test("목록 형식, 접속 실패, 잘못된 오디오, 제한을 넘는 스트림을 각각 구분한다", async () => {
  for (const [phase, code, response] of [
    ["voices", "catalog", () => new Response("<html>no</html>")],
    ["voices", "catalog", () => Response.json({ voices: [match] })],
    ["voices", "model", () => Response.json([{ ...match, models: [] }])],
    [
      "voices",
      "unreachable",
      () => {
        throw new TypeError("network");
      },
    ],
    ["synthesis", "audio", () => Response.json({ url: "https://other.example/invalid" })],
    ["synthesis", "audio", () => new Response("ID3", { headers: { "Content-Type": "audio/mpeg" } })],
    ["synthesis", "audio", () => new Response("x".repeat(72), { headers: { "Content-Type": "audio/mpeg" } })],
    ["synthesis", "audio", () => new Response(new Uint8Array(8000001))],
  ] as const) {
    const result = await serveSpeech(req({ text: "소리가 들리나요?" }), env, (url: string) =>
      phase === "synthesis" && url.endsWith("/v3/voices") ? Response.json([match]) : response(),
    );
    assert.equal(result.status, 503);
    const body = await result.json();
    assert.equal(body.code, code);
    assert.equal(body.phase, phase);
  }
});

test("키가 바뀌면 캐시를 건너뛰고, 목록 조회를 취소하면 합성하지 않는다", async () => {
  let calls = 0;
  const fetcher = async (_url: string, init: RequestInit) => {
    calls++;
    if (init.signal?.aborted) throw new DOMException("aborted", "AbortError");
    return Response.json([match]);
  };
  for (const key of [env.TYPECAST_API_KEY, env.TYPECAST_API_KEY, crypto.randomUUID()]) {
    assert.equal((await serveSpeech(req(), { TYPECAST_API_KEY: key }, fetcher)).status, 200);
  }
  assert.equal(calls, 2);
  const c = new AbortController();
  c.abort();
  const aborted = new Request(req({ text: "중단" }), { signal: c.signal });
  const r = await serveSpeech(aborted, env, fetcher);
  assert.equal(r.status, 503);
  assert.deepEqual(await r.json(), { ok: false, code: "timeout", phase: "voices" });
  assert.equal(calls, 3);
});

test("Content-Length가 없는 분할 음성과 나누어 온 헤더도 원본 바이트 순서로 반환한다", async () => {
  const bytes = Uint8Array.of(255, 251, 144, 100, ...Array(830).fill(0));
  const result = await serveSpeech(
    req({ text: "안녕하세요." }),
    env,
    async (url: string, init: RequestInit) => {
      if (url.endsWith("/v3/voices")) return Response.json([match]);
      const body = JSON.parse(String(init.body));
      assert.equal(body.language, "kor");
      assert.equal(body.model, "ssfm-v31");
      assert.equal(body.output.audio_format, "mp3");
      assert.equal(body.text, "안녕하세요.");
      return new Response(
        new ReadableStream({
          start(c) {
            c.enqueue(bytes.subarray(0, 1));
            c.enqueue(bytes.subarray(1, 20));
            c.enqueue(bytes.subarray(20));
            c.close();
          },
        }),
        { headers: { "Content-Type": "audio/mpeg; charset=binary" } },
      );
    },
  );
  assert.equal(result.status, 200);
  assert.equal(result.headers.get("content-type"), "audio/mpeg");
  assert.deepEqual(new Uint8Array(await result.arrayBuffer()), bytes);
});
