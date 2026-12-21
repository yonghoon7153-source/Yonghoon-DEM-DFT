// Run on the local Pages build only. No TTS calls, credentials, user data or story text in logs.
const pw=require("playwright");
const assert=require("node:assert/strict");
const source=process.env.SITE || "https://127.0.0.1:8874";
if (!/^https?:\/\/(localhost|127\.0\.0\.1):\d+$/.test(source)) throw Error("Local site required");
const key="rehearsal-lab/v1";
async function check(name,browser,reduce) {
  const p=await browser.newPage({ignoreHTTPSErrors:true,viewport:{width:320,height:568},hasTouch:true,
    timezoneId:"Asia/Seoul",locale:"ko-KR",reducedMotion:reduce?"reduce":"no-preference"});
  const requests=[],errors=[];
  const read=()=>p.evaluate(k=>JSON.parse(localStorage.getItem(k)),key);
  p.on("pageerror",e=>errors.push(e.name));
  p.setDefaultTimeout(9800);
  let fail=false;
  await p.route("**/*", async r=>{
    const url=new URL(r.request().url());
    if(url.origin!==source)return r.abort();
    if(url.pathname.includes("/scenes/"))requests.push(url.pathname);
    if(fail && url.pathname.endsWith(".mp4"))return r.abort();
    if(url.pathname.startsWith("/api/"))return r.fulfill({status:503,json:{ok:false}});
    return r.continue();
  });
  await p.clock.setFixedTime(new Date("2028-04-04T12:00:00+09:00"));
  await p.addInitScript(k=>{
    if(localStorage.getItem(k))return;
    const sessions=["2028-04-02","2028-04-03"].map((date,i)=>({
      id:"example"+i,startedAt:date+"T00:00:00Z",date,personaId:"",talkId:"example",
      summary:{durationSec:185,speakingSec:120,syllablesPerMin:290,micAvailable:true,sttAvailable:true},
      qa:[],notes:[],axes:[],transcript:"",timeline:[],findings:[],
    }));
    localStorage.setItem(k,JSON.stringify({settings:{reduceMotion:"system",voiceOn:false,remindOn:false,banmal:false},sessions}));
  },key);
  const btn=(name)=>p.getByRole("button",{name,exact:true});
  const fit=async()=>{
    const ok=await p.evaluate(()=>{
      const root=document.querySelector("dialog[open]")||document.documentElement;
      return root.scrollWidth<=root.clientWidth+1;
    });
    assert.ok(ok,"horizontal overflow");
  };
  try{
    await p.goto(source+"/");
    await p.locator(".memory-notice").waitFor();
    assert.equal(await p.locator("dialog").count(),0);
    const entry=await read();
    assert.equal(entry.eventQueue.length,1);
    await fit();
    await btn("기록").click();
    await p.locator(".memory-seal").waitFor();
    assert.equal(await p.locator(".album img,.album h3,.album video").count(),0);
    assert.equal(requests.length,0);
    await p.locator(".memory-seal").click();
    await p.locator(".memory-film").waitFor();
    if(reduce){
      assert.ok(!requests.some(u=>u.endsWith(".mp4")),"automatic film on reduced motion");
      assert.ok(await p.locator("video").evaluate(v=>v.paused));
      await p.locator(".memory-play").click();
    }
    await p.waitForFunction(()=>document.querySelector("video")?.currentTime>0 ||
                               document.querySelector(".memory-film [role=status]"));
    const decoded=await p.locator("video").count()>0;
    assert.ok(decoded,"film decode");
    if(decoded){
      // WebKit can advance its clock before exposing presentation dimensions.
      await p.waitForFunction(()=>{const v=document.querySelector("video");return v?.videoWidth>0 && v.videoHeight>0;});
      const [w,h,muted]=await p.locator("video").evaluate(v=>[v.videoWidth,v.videoHeight,v.muted]);
      assert.equal(muted,true);
      assert.equal(w/h,16/9);
      await p.waitForFunction(()=>document.querySelector("video")?.currentTime>0.30);
      await p.locator(".memory-play").click();
      if(!(await p.locator("video").evaluate(v=>v.paused))) await p.locator(".memory-play").click();
      assert.equal(await p.locator("video").evaluate(v=>v.paused),true);
    } else await p.locator(".memory-film img").evaluate(img=>img.decode());
    for(const [width,height] of [[320,568],[390,844],[430,870],[734,340],[915,412],[768,1024]]){
      await p.setViewportSize({width,height});
      await fit();
      assert.ok(await p.locator(".memory-play").evaluate(el=>el.clientHeight>=40));
    }
    await p.setViewportSize({width:390,height:844});
    await p.locator(".event-next").click();
    await p.locator(".event .mascot").waitFor();
    await p.locator(".event-text").waitFor();
    assert.equal(await p.locator("video").count(),0);
    assert.equal(await p.locator(".event .mascot canvas").count()===0, reduce);
    await p.locator(".event-next").click();
    await p.locator(".event-text").waitFor();
    await p.locator(".event-next").click();
    await p.locator(".choices button").nth(reduce?1:0).click();
    await p.locator(".event-text").waitFor();
    await p.locator(".event-next").click();
    await p.locator("dialog").waitFor({state:"detached"});
    assert.equal((await read()).eventQueue.length,0);
    assert.equal(Object.keys((await read()).seenEvents).length,1);
    assert.equal((await read()).habit.affinity,entry.habit.affinity);
    await p.reload();await btn("기록").click();
    await p.locator(".album h3").waitFor();
    assert.equal(await p.locator(".memory-card").count(),1);
    await p.locator(".memory-card img").evaluate(img=>img.decode());
    await fit();
    await p.getByRole("button",{name:/다시 읽기/}).click();
    await btn("닫기").click();
    assert.equal((await read()).habit.affinity,entry.habit.affinity);
    fail=true;
    await p.getByRole("button",{name:/영상 보기/}).click();
    if(reduce)await p.locator(".memory-play").click();
    await p.locator(".memory-film [role=status]").waitFor();
    await p.locator(".memory-film img").evaluate(img=>img.decode());
    fail=false;
    if(decoded){
      await p.locator(".memory-play").click();
      await p.waitForFunction(()=>document.querySelector("video")?.ended);
      const count = requests.filter(u=>u.endsWith(".mp4")).length;
      await p.locator("video").evaluate(v=>{
        v.addEventListener("timeupdate",()=>{
          if (!v.ended && v.currentTime>.35 && v.currentTime<v.duration-.15) v.dataset.advanced="1";
        });
        v.addEventListener("ended",()=>{v.dataset.completed="1";},{once:true});
      });
      await p.locator(".memory-play").click();
      await p.waitForFunction(()=>document.querySelector("video")?.dataset.completed==="1");
      assert.equal(await p.locator("video").getAttribute("data-advanced"),"1");
      assert.equal(requests.filter(u=>u.endsWith(".mp4")).length,count,"no duplicate fetch on replay");
    }
    await p.getByRole("button",{name:/영상 닫기/}).click();
    await btn("홈").click();
    await btn("설정").first().click();
    await p.getByLabel("오늘의 날씨",{exact:true}).selectOption("clear");
    await p.getByLabel("새 추억 모으기").uncheck();
    await fit();
    assert.equal((await read()).settings.collectMoments,false);
    assert.ok((await read()).settings.skyToday);
    assert.equal(errors.length,0);
    console.log("PASS",name,reduce?"reduced":"animated",decoded?"native H264":"poster fallback","local retention, choice, retry, 2 full plays, 6 widths");
  }finally{await p.close();}
}
(async()=>{
  for(const name of ["chromium","webkit"]){
    const opts=name==="chromium"?{executablePath:process.env.TEST_CHROMIUM,args:["--enable-unsafe-swiftshader"]}:{};
    const browser=await pw[name].launch(opts);
    try{for(const reduce of [true,false])await check(name,browser,reduce);}
    finally{await browser.close();}
  }
})().catch(e=>{console.error(e.name,e.stack.match(/collection.browser.cjs:\d+/g));process.exitCode=1;});
