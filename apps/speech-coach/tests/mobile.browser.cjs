// npm run build 후 Playwright로 실행. 로컬 dist와 리그 원본만 사용하고 실제 카메라·마이크와 외부 통신은 차단한다.
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const { chromium, webkit } = require("playwright");
const dist = path.resolve(__dirname, "../dist");
const origin = "https://speech-coach.test";
const key = "rehearsal-lab/v1";
const sizes = [[320,568], [390,844], [430,932], [568,320], [844,390], [932,430], [768,1024], [1024,768]];
const errors = [];
const issues = [];
const button = (p, name) => p.getByRole("button", { name, exact:true });
const calls = p => p.evaluate(() => window.calls.length);
const stopped = p => p.evaluate(() => window.streams.every(s => s.getTracks().every(t => t.readyState === "ended")));

async function open(browser, mode) {
  const p = await browser.newPage({ locale:"ko-KR", timezoneId:"Asia/Seoul", viewport:{ width:320, height:568 }, isMobile:true, hasTouch:true });
  p.setDefaultTimeout(7500);
  if (mode === "noFonts") await p.emulateMedia({ reducedMotion:"reduce" });
  p.on("pageerror", e => errors.push([mode,String(e)]));
  await p.route("**/*", r => {
    const {origin:host, pathname} = new URL(r.request().url());
    if (host !== origin || (mode === "noFonts" && pathname.endsWith(".woff2"))) return r.abort();
    if (pathname.includes("/vision_bundle-")) return r.fulfill({ contentType:"text/javascript", body:
      "export const FilesetResolver={forVisionTasks:async()=>({})},FaceLandmarker={createFromOptions:async()=>({detectForVideo:()=>({}),close(){}})}" });
    const f = path.resolve(dist, pathname === "/" ? "index.html" : pathname.slice(1));
    if (!f.startsWith(dist + path.sep) || !fs.existsSync(f)) return r.fulfill({ status:404 });
    return r.fulfill({ path:f });
  });
  await p.clock.setFixedTime(new Date("2026-12-17T12:00:00+09:00"));
  await p.addInitScript(({key,mode}) => {
    localStorage.setItem(key, JSON.stringify({ settings:{
      useCamera:true, useStt:true, reduceMotion:mode === "noFonts" ? "system" : "on",
      mascotSize:mode === "legacy" ? "l" : mode === "noFonts" ? "s" : "m",
      remindOn:false, voiceOn:mode === "noFonts", saveVideo:true,
    }}));
    const prop = (o,k,v) => Object.defineProperty(o,k,{ configurable:true, value:v });
    window.calls = [];
    window.streams = [];
    window.mode = mode;
    for (const api of ["SpeechRecognition","webkitSpeechRecognition"]) prop(window,api,undefined);
    prop(navigator, "permissions", { query: async () => { throw new TypeError("unsupported"); } });
    prop(navigator, "wakeLock", { request: async () => { throw new DOMException("denied","NotAllowedError"); } });
    prop(screen,"orientation",undefined);
    if (mode === "insecure") prop(window, "isSecureContext", false);
    if (mode !== "record") prop(window, "MediaRecorder", undefined);
    if (mode === "legacy") {
      for (const [o,k] of [[window,"AbortController"], [HTMLDialogElement.prototype,"showModal"],
        [Object,"hasOwn"],[Object,"fromEntries"],[Array.prototype,"at"],[String.prototype,"matchAll"]]) prop(o,k,undefined);
      prop(window, "webkitAudioContext", window.AudioContext);
      prop(window, "AudioContext", undefined);
      prop(navigator, "permissions", undefined);
      prop(navigator, "wakeLock", undefined);
    }
    const fakeDevices = mode === "record" && navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
    prop(navigator, "mediaDevices", { getUserMedia: async c => {
      window.calls.push(c);
      const m = window.mode;
      if (m === "deny" || (m === "mic" && c.video) || (m === "camera" && c.audio))
        throw new DOMException("denied", "NotAllowedError");
      if (m === "missing" || m === "busy") throw new DOMException("device",m === "busy" ? "NotReadableError" : "NotFoundError");
      if (m === "record") {
        const stream = await fakeDevices(c);
        window.streams.push(stream);
        return stream;
      }
      const stream = new MediaStream();
      window.streams.push(stream);
      if (c.audio) {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        stream.addTrack(ctx.createMediaStreamDestination().stream.getAudioTracks()[0]);
      }
      if (c.video) {
        const canvas = document.createElement("canvas");
        canvas.width = 640; canvas.height = 480;
        const ctx = canvas.getContext("2d");
        const track = canvas.captureStream(10).getVideoTracks()[0];
        stream.addTrack(track);
        function draw() {
          ctx.fillStyle = "#4d687d"; ctx.fillRect(0,0,640,480);
          ctx.fillStyle = "#d7effc"; ctx.beginPath(); ctx.arc(320,240,220,0,Math.PI*2); ctx.fill();
          if (track.readyState === "live") requestAnimationFrame(draw);
        }
        draw();
      }
      return stream;
    } });
  },{key,mode});
  await p.goto(origin);
  await p.locator(".screen-home").waitFor();
  return p;
}
async function setup(p) {
  await button(p,"연습").tap();
  await p.locator("button.sticky").waitFor();
  assert.equal(await calls(p),0);
}
async function start(p) {
  await setup(p);
  await p.locator("button.sticky").tap();
}

async function layout(p, screen, pairs=sizes) {
  for (const [width,height] of pairs) {
    await p.setViewportSize({ width,height });
    for (const scale of [100,200]) {
      const found = await p.evaluate(async scale => {
        const style = document.documentElement.style;
        style.fontSize = scale+"%";
        const portrait = innerWidth === 390, landscape = innerWidth === 844;
        style.setProperty("--safe-t", portrait ? "47px" : "0px");
        style.setProperty("--safe-b", portrait ? "34px" : landscape ? "21px" : "0px");
        for (const side of ["l","r"]) style.setProperty("--safe-"+side, landscape ? "44px" : "0px");
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const problems = [];
        const w = window.innerWidth, h = window.innerHeight;
        if (document.documentElement.scrollWidth > w + 1) problems.push("document overflow " + document.documentElement.scrollWidth);
        for (const el of document.querySelectorAll("button,input,a,select,summary,.live-info,.camera-panel,.card,.stage,.tabbar,.live-actions,.qcard")) {
          const r = el.getBoundingClientRect();
          if (!r.width || !r.height) continue;
          const label = el.tagName+"."+el.className+":"+el.textContent.slice(0,10);
          if (r.left < -1 || r.right > w + 1 || (!el.matches("input,select") && el.scrollWidth > el.clientWidth + 2))
            problems.push(label+" overflow "+Math.round(r.left)+"/"+Math.round(r.right)+" "+el.scrollWidth+"/"+el.clientWidth);
          if (el.matches("button,input,a,select,summary") && (r.width < 43.99 || r.height < 43.99))
            problems.push(label+" target "+r.width+"×"+r.height);
          if (el.matches(".live-actions button,.tabbar button,.camera-panel,.live-info") && (r.top < -1 || r.bottom > h+1))
            problems.push(label+" obscured");
          if (el.matches(".live-actions button,.tabbar button,.camera-panel") &&
              (r.left < (landscape ? 43 : -1) || r.right > w - (landscape ? 43 : -1) ||
               r.bottom > h - (landscape ? 20 : portrait ? 33 : -1))) problems.push(label+" unsafe area");
          if (el.matches(".live-actions button,.tabbar button") && !el.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))) problems.push(label+" covered");
        }
        const video = document.querySelector(".preview");
        if (video) {
          const v = video.getBoundingClientRect(), a = document.querySelector(".live-actions").getBoundingClientRect();
          const avatar = document.querySelector(".live-top .mascot");
          const box = avatar.getBoundingClientRect(), status = document.querySelector(".live-top .muted").getBoundingClientRect();
          if (Math.abs(box.width-box.height) > 1 || box.left < status.right-1 || box.bottom > v.top+1 || box.right > w+1)
            problems.push("camera mascot overlap or distortion");
          if (scale === 100 && w >= 390 && h >= 768 && Math.abs(box.width-parseFloat(avatar.style.width)) > 1)
            problems.push("camera mascot size "+box.width+" instead of "+avatar.style.width);
          if (!video.playsInline || !video.muted || !video.srcObject || getComputedStyle(video).objectFit !== "contain" ||
            v.height < 58 || v.width < 100 || v.top < 0 || v.bottom > a.top+1 || v.top < document.querySelector(".live-top").getBoundingClientRect().bottom-1) problems.push("video "+v.width+"×"+v.height);
        }
        return problems;
      }, scale);
      if (found.length) issues.push([screen,width,height,scale,...found]);
      if (process.env.TEST_SHOTS && [320,390,568,844].includes(width)) {
        fs.mkdirSync(process.env.TEST_SHOTS,{recursive:true});
        await p.screenshot({path:path.join(process.env.TEST_SHOTS,[screen,width,scale].join("-")+".png")});
      }
    }
  }
  await p.evaluate(() => {
    for (const k of ["font-size","--safe-t","--safe-b","--safe-l","--safe-r"]) document.documentElement.style.removeProperty(k);
  });
}
async function fonts(p, blocked = false) {
  const result = await p.evaluate(async () => {
    await document.fonts.ready;
    return {
      loaded: Array.from(document.fonts).filter(f => f.status === "loaded").map(f => f.family.replace(/["']/g,"")).sort(),
      title: getComputedStyle(document.querySelector("h1")).fontFamily,
      body: getComputedStyle(document.body).fontFamily,
    };
  });
  assert.match(result.title, /Jua.*SUIT/);
  assert.match(result.body, /SUIT.*sans-serif/);
  assert.deepEqual(result.loaded,blocked ? [] : ["Jua","SUIT"]);
}

async function fallbackFonts(browser, engine) {
  const p = await open(browser, "noFonts");
  try {
    await fonts(p, true);
    await p.locator(".app.reduce-motion").waitFor();
    const mission = p.locator(".mission button.primary");
    assert.equal(await mission.evaluate(el=>getComputedStyle(el).transitionDuration), "0s");
    assert.equal(await p.locator(".bubble").first().evaluate(el=>getComputedStyle(el).animationName), "none");
    await layout(p,engine+"-system-home",sizes.slice(0,5));
    // 확대 시 첫 화면 밖으로 내려가도 하단 탭에 가려지지 않도록 스크롤할 수 있어야 한다.
    await p.setViewportSize({ width:320, height:568 });
    await p.evaluate(()=>{ document.documentElement.style.fontSize="200%"; });
    await mission.evaluate(el=>el.scrollIntoView({block:"center"}));
    await mission.tap();
    await p.locator("button.sticky").waitFor();
    assert.equal(await calls(p),0);
    await p.locator("button.sticky").tap();
    await p.locator(".preview").waitFor();
    await layout(p,engine+"-system-live",sizes.slice(0,5));
    await button(p,"끝내기").tap();
    await p.locator(".screen-report").waitFor();
    assert.ok(await stopped(p));
    console.log("PASS",engine,"Jua + SUIT, blocked font fallback, reduced motion, mission");
  } finally { await p.close(); }
}

async function rotation(browser,engine) {
  const p = await open(browser,"legacy");
  try {
    await fonts(p);
    for (const screen of ["home","settings","history","tips"]) {
      if (screen === "settings") await button(p,"설정").tap();
      if (screen === "history") await button(p,"기록").tap();
      if (screen === "tips") await button(p,"팁북").tap();
      await p.locator(".screen-"+screen).waitFor();
      await layout(p,engine+"-"+screen);
    }
    await setup(p);
    await layout(p,engine+"-setup");
    await p.locator("button.sticky").tap();
    await p.locator(".live-actions").waitFor();
    assert.match(await p.locator(".live-info").textContent(),/녹화를 지원하지/);
    assert.match(await p.locator(".live-info").textContent(),/받아쓰기를 지원하지/);
    await p.waitForFunction(() => document.querySelector(".preview")?.videoWidth === 640);
    assert.equal(await p.locator(".preview").evaluate(v=>v.srcObject.getAudioTracks().length),0);
    await layout(p,engine+"-live");
    await button(p,"질문 받기").tap();
    await p.locator(".qcard").waitFor();
    await layout(p,engine+"-question",sizes.slice(0,5));
    await button(p,"답변 끝").tap();
    assert.equal(await calls(p),1);
    await p.evaluate(() => {
      Object.defineProperty(document,"hidden",{configurable:true,value:true});
      document.dispatchEvent(new Event("visibilitychange"));
    });
    await button(p,"이어서 하기").waitFor();
    assert.ok(await stopped(p));
    await p.evaluate(() => {
      Object.defineProperty(document,"hidden",{configurable:true,value:false});
      document.dispatchEvent(new Event("visibilitychange"));
    });
    assert.equal(await calls(p),1);
    await button(p,"이어서 하기").tap();
    await p.locator(".live-actions").waitFor();
    await p.evaluate(() => window.streams[1].getTracks()[0].dispatchEvent(new Event("ended")));
    await button(p,"이어서 하기").waitFor();
    assert.equal(await calls(p),2);
    assert.ok(await stopped(p));
    await button(p,"여기까지 끝내기").tap();
    await p.locator(".screen-report").waitFor();
    await layout(p,engine+"-report");
    console.log("PASS",engine,"question, hidden, reconnect, track end");
  } finally { await p.close(); }
}

async function permissions(b, engine) {
  for (const [mode, text] of [["deny",/권한/],["missing",/찾지 못했어요/],["busy",/통화/],
    ["insecure",/https/],["mic",/마이크만/],["camera",/카메라만/]]) {
    const p = await open(b,mode);
    try {
      await start(p);
      if (mode === "camera" || mode === "mic") {
        await p.locator(".live-top").waitFor();
        assert.match(await p.locator(".live-top").innerText(), text);
        assert.match(await p.locator(".warn-box").innerText(), /권한/);
        if (mode === "camera") await p.waitForFunction(()=>document.querySelector("video")?.videoWidth>0);
        else assert.equal(await p.locator("video").count(),0);
        await p.evaluate(() => window.dispatchEvent(new Event("pagehide")));
        await button(p,"여기까지 끝내기").tap();
        await p.locator(".screen-report").waitFor();
        assert.ok(await stopped(p));
        const rec = await p.evaluate(k=>JSON.parse(localStorage.getItem(k)).sessions.slice(-1)[0],key);
        assert.equal(rec.summary.micAvailable, mode === "mic");
        assert.equal(rec.summary.syllablesPerMin,null);
        assert.equal(rec.summary.longPausesPer3Min,null);
      } else {
        assert.match(await p.locator(".warn-box[role=alert]").innerText(), text);
        await p.locator(".permission-help summary").tap();
        assert.match(await p.locator(".permission-help").innerText(),/Safari.*Chrome.*삼성 인터넷/s);
        assert.equal(await calls(p), mode === "insecure" ? 0 : 3);
        if (mode === "deny") {
          await layout(p,engine+"-denied",sizes.slice(0,4));
          await p.evaluate(()=>{window.mode="ok";});
          await button(p,"다시 시도").tap();
          await p.locator(".live-actions").waitFor();
          assert.equal(await calls(p),4);
          await button(p,"끝내기").tap();
          await p.locator(".screen-report").waitFor();
          assert.ok(await stopped(p));
        } else {
          const before = await calls(p);
          await button(p,"기기 없이 연습").tap();
          await button(p,"질문 받기").tap();
          await button(p,"답변 끝").tap();
          await button(p,"끝내기").tap();
          await p.getByText("수동 연습을 마쳤어요").waitFor();
          assert.equal(await calls(p),before);
          assert.equal(await p.evaluate(k=>JSON.parse(localStorage.getItem(k)).sessions.length,key),0);
        }
      }
    } finally { await p.close(); }
  }
  console.log("PASS",engine,"deny, missing, busy, insecure, mic, camera, manual, retry, pagehide");
}

async function record(b) {
  // Chromium의 --use-fake-device-for-media-stream 장치에 브라우저 내장 녹화기와 재생기를 연결한다.
  const p = await open(b,"record");
  try {
    await start(p);
    for (const part of [1,2]) {
      await p.waitForFunction(()=>document.querySelector(".preview")?.videoWidth>0);
      await p.waitForFunction(()=>document.querySelector(".preview")?.currentTime>0.8);
      assert.match(await p.locator(".live-top").innerText(),/녹화 중/);
      assert.match(await p.locator(".rec.recording").innerText(),/●/);
      assert.equal(await p.evaluate(()=>window.streams.slice(-1)[0].getTracks().length),2);
      await button(p, part===1 ? "멈춤" : "끝내기").tap();
      if (part === 1) {
        await button(p,"이어서 하기").waitFor();
        assert.ok(await stopped(p));
        await button(p,"이어서 하기").tap();
      }
    }
    await p.locator(".screen-report .recording-player button").tap();
    assert.ok(await stopped(p));
    const player = p.locator(".recording-player");
    await player.locator("select").waitFor();
    assert.equal(await player.locator("option").count(),2);
    for (const i of [0,1]) {
      if (i) await player.locator("select").selectOption("1");
      await p.waitForFunction(()=>document.querySelector(".recording-player video")?.videoWidth>0);
      await player.locator("video").evaluate(v=>{ v.muted=true; return v.play(); });
      await p.waitForFunction(()=>document.querySelector(".recording-player video").currentTime>0);
      assert.match(await player.locator("a[download]").getAttribute("download"),/\.(mp4|webm)$/);
    }
    await layout(p,"chromium-player",sizes.slice(0,4));
    await player.locator("video").evaluate(v=>v.dispatchEvent(new Event("error")));
    assert.match(await player.locator(".warn-box").innerText(), /내려받아/);
    await button(p.locator(".tabbar"),"기록").tap();
    await p.locator(".screen-history .recording-player button").first().tap();
    await p.locator(".recording-player a[download]").waitFor();
    await button(p,"파일 지우기").tap();
    await p.locator(".recording-player").waitFor({state:"detached"});
    console.log("PASS chromium native recorder, 2 clips, playback, error, storage, cleanup");
  } finally { await p.close(); }
}

// 같은 자세에서 홍조만 지워 비교한다. 피부 안의 색은 바뀌되 투명한 배경의 알파는 그대로여야 한다.
async function cheekEdges(browser, engineName) {
  const p = await browser.newPage();
  const rig = path.resolve(__dirname, "../src/mascot/rig");
  try {
    await p.route("**/*", r => {
      const u = new URL(r.request().url());
      if (u.origin !== origin) return r.abort();
      if (u.pathname === "/") return r.fulfill({contentType:"text/html",body:"<!doctype html>"});
      const file = path.resolve(rig, "." + u.pathname);
      return file.startsWith(rig + path.sep) ? r.fulfill({path:file}) : r.abort();
    });
    await p.goto(origin);
    const checks = await p.evaluate(async () => {
      const {engine} = await import("./rig.js");
      const atlas = await (await fetch("./atlas.json")).json();
      const {ranges} = await (await fetch("./presets.json")).json();
      const pose = Object.fromEntries(Object.entries(ranges).map(([k,v]) => [k,v[2]]));
      const still = {mid:0,tip:0,lock:0,fringe:0,pin:0,wind:0};
      const image = new Image();
      image.src = "./texture.webp";
      const directions = new Image();
      directions.src = "./angles.webp";
      await Promise.all([image.decode(), directions.decode()]);
      function canvas(w,h) {
        const c = document.createElement("canvas");
        c.width=w; c.height=h; return c;
      }
      const empty = canvas(image.width,image.height).getContext("2d");
      empty.drawImage(image,0,0);
      for (const {sx,sy,w,h} of [atlas.layers.blushL,atlas.layers.blushR]) empty.clearRect(sx,sy,w,h);
      const views = [image,empty.canvas].map(sheet => {
        const c = canvas(atlas.N,atlas.N);
        return {c,rig:engine(c,sheet,atlas,["labcoat","blouse","cardigan","jacket","bolero"],directions)};
      });
      const area = canvas(520,295).getContext("2d",{willReadFrequently:true});
      try {
        // 고개를 크게 기울일 때 목과 후드 사이에 남았던 옛 목선. 실제 합성 결과로 확인한다.
        const coat = views[0];
        coat.rig.render({...pose, x:-24, y:16, z:-18, body:10},
          {...still, lock:23, mid:29, tip:-53, fringe:4.6, wind:2}, [1,0,0,0,0]);
        area.drawImage(coat.c, -723, -680);
        const gap = area.getImageData(0, 0, 5, 14).data;
        for (let i=3; i<gap.length; i+=4) {
          if (gap[i] > 4) throw new Error("안감에 목선 잔상 " + gap[i]);
        }
        // 정면과 중간 원화 사이를 지날 때 후드 위의 가는 잔머리는 단일 획이어야 한다.
        // 이전에는 아래쪽 9행이 두 갈래로 나뉘고 두 획이 모두 반투명해졌다.
        coat.rig.render({...pose,x:3.2}, still, [1,0,0,0,0]);
        area.clearRect(0,0,30,17);
        area.drawImage(coat.c,810,674,30,17,0,0,30,17);
        const tips = area.getImageData(0,0,30,17).data;
        for (let y=0; y<17; y++) {
          let runs=0, peak=0, ink=false;
          for (let x=0; x<30; x++) {
            const a=tips[4*(30*y+x)+3];
            if (a>46 && !ink) runs++;
            ink=a>46;
            peak=Math.max(peak,a);
          }
          if (runs!==1 || peak<155) throw new Error("잔머리 겹침 또는 끊김 " + JSON.stringify({y,runs,peak}));
        }
        return [-24,-1,0,1.6,3.2,4.8,6.4,7.3,8.2,9.1,10,24].map(x => {
          const [dark,bare] = views.map(({c,rig}) => {
            rig.render({...pose,x,blush:1},still,[1,0,0,0,0]);
            area.clearRect(0,0,520,295);
            area.drawImage(c,-385,-375);
            return area.getImageData(0,0,520,295).data;
          });
          let pigment=0, spill=0;
          for (let i=0;i<dark.length;i+=4) {
            if (Math.abs(dark[i+1]-bare[i+1])>5) pigment++;
            spill=Math.max(spill,dark[i+3]-bare[i+3]);
          }
          // A bad ear mask exposes the background through the temple. Check
          // alpha on the bare render so opaque blush cannot hide a missing patch.
          let templeAlpha=255;
          const inspect = (left,top,right,bottom) => {
            for(let y=top;y<bottom;y++) for(let u=left;u<right;u++) {
              const a=bare[((y-375)*520+u-385)*4+3];
              templeAlpha=Math.min(templeAlpha,a);
            }
          };
          inspect(458,383,827,492);
          if(x<=0) inspect(789,490,810,559);
          if(x>=0 && x<=6.4) inspect(454,490,469,528);
          return {x,pigment,spill,templeAlpha,mode:views[0].rig.mode};
        });
      } finally {
        for (const v of views) v.rig.dispose();
      }
    });
    for (const row of checks) {
      assert.ok(row.pigment>1000 && row.spill<=2 && row.templeAlpha>=247, engineName+" "+JSON.stringify(row));
    }
    console.log("PASS",engineName,checks[0].mode,"single wisp, clean collar and temple, blush inside jaw, max alpha delta",Math.max(...checks.map(v=>v.spill)));
  } finally { await p.close(); }
}

async function run(kind) {
  const engine = kind.name();
  const b = await kind.launch(kind === chromium ? {
    executablePath:process.env.TEST_CHROMIUM || undefined,
    args:["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"],
  } : {});
  try {
    await cheekEdges(b,engine);
    await rotation(b,engine);
    await fallbackFonts(b,engine);
    await permissions(b,engine);
    if (kind === chromium) await record(b);
  } finally { await b.close(); }
}
(async () => {
  await Promise.all([chromium, webkit].map(run));
  assert.deepEqual(errors,[]);
  if (issues.length) { console.log(JSON.stringify(issues)); throw Error("layout errors: "+issues.length); }
  console.log("PASS Chromium + WebKit layouts, 100% and 200%, 44px targets");
})().catch(e=>{ console.error(e, errors); process.exitCode = 1; });
