// Destructive only to this test's fresh, local browser context. No event content in output.
// SITE=https://127.0.0.1:PORT node tests/films.browser.cjs
const pw = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const base = process.env.SITE || "https://127.0.0.1:8874";
if (!/^https?:\/\/(localhost|127\.0\.0\.1):\d+\/?$/.test(base)) throw Error("Use a local build");
const json = (f) => JSON.parse(fs.readFileSync("public/events/" + f));
const index = json("index.json");
const all = [...index.files.map(json), ...json(index.collection)].filter(x => x.film);
const seen = Object.fromEntries(all.map(x=>[x.id,"2026-01-01"]));

async function run(engine) {
  const browser = await pw[engine].launch(engine === "chromium"
    ? {executablePath:process.env.TEST_CHROMIUM,args:["--enable-unsafe-swiftshader"]} : {});
  let checked = 0, total = 0, dropped = 0;
  try {
    const page = await browser.newPage({viewport:{width:390,height:844},hasTouch:true,
      reducedMotion:"no-preference",ignoreHTTPSErrors:true,locale:"ko-KR"});
    const network = [], errors = [];
    page.on("request",req=>{ if(req.url().endsWith(".mp4"))network.push(req.url()); });
    page.on("pageerror",e=>errors.push(e.name));
    page.setDefaultTimeout(20000);
    await page.addInitScript(seenEvents=>{
      localStorage.setItem("rehearsal-lab/v1",JSON.stringify({seenEvents,settings:{
        voiceOn:false,remindOn:false,collectMoments:false,reduceMotion:"off"
      }}));
      const refs = new Set();
      const make = URL.createObjectURL, free = URL.revokeObjectURL;
      URL.createObjectURL = function(data) {
        const id = make.call(URL,data);
        if ((window.MediaSource && data instanceof MediaSource) || data.type?.startsWith("video/")) refs.add(id);
        return id;
      };
      URL.revokeObjectURL = function(id) { refs.delete(id); return free.call(URL,id); };
      window.countMedia = () => refs.size;
      document.addEventListener("timeupdate",e=>{
        const v = e.target;
        if(v instanceof HTMLVideoElement && v.currentTime > .3 && v.currentTime < v.duration - .3)
          v.dataset.ticks = 1 + Number(v.dataset.ticks || 0);
      },true);
    },seen);
    await page.goto(base);
    await page.getByRole("button",{name:"기록",exact:true}).click();
    await page.locator(".memory-actions").first().waitFor();
    const cards = page.locator(".memory-card:has(.memory-actions [aria-expanded])");
    assert.equal(await cards.count(),all.length);
    assert.equal(network.length,0);
    for (let i=0; i<all.length; i++) {
      const card = cards.nth(i);
      const toggle = card.locator(".memory-actions [aria-expanded]");
      await card.scrollIntoViewIfNeeded();
      await toggle.click();
      await card.scrollIntoViewIfNeeded();
      await page.waitForFunction(() => document.querySelector(".album video")?.ended ||
        document.querySelector(".album .memory-film [role=status]"));
      assert.equal(await card.locator("video").count(),1);
      assert.equal(await card.locator("video").evaluate(v=>v.muted && v.ended && v.videoWidth/v.videoHeight===16/9
        && Number(v.dataset.ticks)>=3 && window.countMedia()===1),true);
      const [drawn,skipped] = await card.locator("video").evaluate(v=>{
        const q = v.getVideoPlaybackQuality?.();
        return [q?.totalVideoFrames || 0,q?.droppedVideoFrames || 0];
      });
      total += drawn;
      dropped += skipped;
      await toggle.click();
      await page.waitForFunction(()=>!document.querySelector(".album video") && window.countMedia()===0);
      checked++;
    }
    assert.equal(network.length,all.length);
    assert.equal(new Set(network).size,all.length);
    assert.equal(errors.length,0);
    console.log("PASS",engine,checked,"complete plays, one fetch each, zero retained media URLs", {total,dropped});
  } catch (e) {
    console.error(engine,e.name,"after",checked,"plays",e.stack.match(/films.browser.cjs:\d+/g));
    process.exitCode = 1;
  } finally {
    await browser.close();
  }
}
(async()=>{ for (const name of ["chromium","webkit"]) await run(name); })();
