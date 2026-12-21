import asyncio
async def main():
 from playwright.async_api import async_playwright
 import base64,sys,json
 pw=await async_playwright().start()
 b=await pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 tag,mode=sys.argv[1:3]
 p=await b.new_page(viewport={'width':390,'height':800},is_mobile=True,has_touch=True,device_scale_factor=1.5,locale='ko-KR')
 p.set_default_timeout(60000)
 p.on('response',lambda r: print(r.status,r.url[:120]) if r.status>=400 or 'tts' in r.url else None)
 p.on('pageerror',lambda e:print('ERROR',str(e)[:200]))
 await p.add_init_script("""window.mode='"""+mode+"""';window.framesLog=[];window.eventsLog=[];window.recording=false
 const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){eventsLog.push(['audio',performance.now(),this.buffer?.duration]);this.addEventListener('ended',()=>eventsLog.push(['end',performance.now()]));return start.apply(this,a)}
 let gl=WebGL2RenderingContext.prototype,upload=gl.texImage2D;
 if(mode==='missing')gl.texImage2D=function(...a){if(a[3]===1024&&a[4]===640){eventsLog.push(['skipped',performance.now()]);return}return upload.apply(this,a)}
 if(mode==='cpu')window.WebGL2RenderingContext=undefined
 let seen=new WeakMap(),get=gl.getUniformLocation,set=gl.uniform4f;
 gl.getUniformLocation=function(...args){let l=get.apply(this,args);if(l)seen.set(l,args[1]);return l}
 gl.uniform4f=function(l,...args){if(['face','eyelid','head','torso','tail','expression','wear','articulation'].includes(seen.get(l)))window['m'+seen.get(l)]=args.map(v=>+v.toFixed(4));return set.call(this,l,...args)}
 let last='',prev=0;function sample(t){
  let m=document.querySelector('.mascot'),button=document.querySelector('.opening-cue button,.stage-talk button'),label=button?.ariaLabel||button?.innerText,el=m?.querySelector('canvas,img');
  let s=[label,m?.ariaLabel,m?.dataset.wardrobe,el?.tagName,el?.src?.split('/').pop()?.slice(0,36)].join('|')
  if(s!==last)eventsLog.push([last=s,performance.now()])
  if(recording&&el&&el.width!==36&&t-prev>=93&&framesLog.length<180){prev=t;let c=document.createElement('canvas');c.width=c.height=320;try{c.getContext('2d').drawImage(el,0,0,320,320);let lip=m.querySelector('canvas[aria-hidden]');if(lip)c.getContext('2d').drawImage(lip,177*320/384,176*320/384,30,26*320/384);
  framesLog.push([performance.now(),label,c.toDataURL(),lip?'strip':el.tagName==='IMG'?'poster':window.mface,m.ariaLabel,m.dataset.wardrobe,window.mhead,window.mtorso,window.meyelid,window.mtail,window.mexpression,window.mwear,window.marticulation])}catch{}}
  requestAnimationFrame(sample)}requestAnimationFrame(sample)
 """)
 def tap(t):
  print("tap",t)
  btn=p.get_by_text(t,exact=True).first
  btn.tap(timeout=40000)
 
 def snap(t):p.screenshot(path=tag+t+'.png')
 async def save(x):
  frames=await p.evaluate('()=>{recording=false;return framesLog.splice(0)}')
  print(x,len(frames),await p.evaluate('eventsLog.slice(-5)'))
  for i,(t,l,d,*_) in enumerate(frames):
   open(f'{tag}{x}{i:02}.png','wb').write(base64.b64decode(d.split(',')[1]))
  json.dump([f[:2]+f[3:] for f in frames],open(tag+x+'.json','w'),ensure_ascii=False)
 await p.add_init_script("""localStorage.setItem("rehearsal-lab/v1",JSON.stringify({flags:{'measurement:v1':true},lastGreetDate:new Date().toLocaleDateString('sv-SE'),settings:{voiceOn:true,useStt:false,saveVideo:false}}))""")
 print((await p.goto('http://127.0.0.1:4173/')).headers.get('x-rehearsal-build'))
 async def record():
  await p.evaluate('()=>{framesLog=[];recording=true;eventsLog=[]}')
 m=p.locator('.stage .mascot')
 await m.locator('.mascot-rig canvas').wait_for()
 await p.wait_for_function('()=>window.mtorso && document.querySelector(".mascot").ariaLabel==="용순이, 기본"')
 cdp=await p.context.new_cdp_session(p)
 rect=await m.bounding_box()
 print(rect)
 async def mark(name):
  await p.evaluate('x=>window.mark=x',name)
 async def gesture(kind,x=.5,y=.5):
  cdp.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=[] if kind=='End' else [dict(x=rect['x']+rect['width']*x,y=rect['y']+rect['height']*y)]))
 await p.evaluate("""()=>{for(let e of ['pointerdown','pointerup','pointercancel'])document.addEventListener(e,()=>eventsLog.push([e,performance.now()]),true)}""")
 await p.wait_for_timeout(800)
 import time
 async def rapid(kind):
  x,y={'single':(.54,.52),'body':(.37,.73),'cheek':(.43,.36),'repeat':(.52,.48)}[kind]
  await record()
  await p.wait_for_timeout(600)
  tasks=[]
  for i in range(36 if kind=='repeat' else 8):
   ev={'type':'touchEnd' if i%2 else 'touchStart','timestamp':time.time(),'touchPoints':[] if i%2 else [dict(x=rect['x']+rect['width']*x,y=rect['y']+rect['height']*y)]}
   tasks.append(asyncio.create_task(cdp.send('Input.dispatchTouchEvent',ev)))
   await asyncio.sleep(.065 if i%2==0 else .145)
  await asyncio.gather(*tasks)
  await p.wait_for_timeout(5950)
  json.dump(await p.evaluate('eventsLog'),open(tag+kind+'time.json','w'))
  await save(kind)
  print('end',await p.evaluate('[mface,mtorso,meyelid]'))
 for kind in sys.argv[3:]:await rapid(kind)
 for route in ["prep","live"]:
  if route=="prep":
   await p.get_by_text("연습",exact=True).first.tap()
   await p.get_by_text("학회 리뷰어",exact=True).first.tap()
  else: await p.get_by_text("기기 없이",exact=True).first.tap()
  m=p.locator((".opening-cue" if route=="prep" else ".live-mascot")+" .mascot[data-wardrobe=jacket]")
  await m.locator(".mascot-rig canvas").wait_for()
  await m.scroll_into_view_if_needed()
  await p.wait_for_timeout(1700)
  rect=await m.bounding_box()
  print(route,rect)
  tag="b"+route
  await rapid("repeat")
 await b.close(); await pw.stop()
asyncio.run(main())