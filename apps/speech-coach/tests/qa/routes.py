from playwright.sync_api import sync_playwright
import base64,sys,json
pw=sync_playwright().start()
b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
tag,mode=sys.argv[1:3]
p=b.new_page(viewport={'width':390,'height':800},is_mobile=True,has_touch=True,device_scale_factor=1.5,locale='ko-KR')
p.set_default_timeout(60000)
p.on('response',lambda r: print(r.status,r.url[:120]) if r.status>=400 or 'tts' in r.url else None)
p.on('pageerror',lambda e:print('ERROR',str(e)[:200]))
p.add_init_script("""window.mode='"""+mode+"""';window.framesLog=[];window.eventsLog=[];window.recording=false
const start=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){eventsLog.push(['audio',performance.now(),this.buffer?.duration]);this.addEventListener('ended',()=>eventsLog.push(['end',performance.now()]));return start.apply(this,a)}
let gl=WebGL2RenderingContext.prototype,upload=gl.texImage2D;
if(mode==='missing')gl.texImage2D=function(...a){if(a[3]===1024&&a[4]===640){eventsLog.push(['skipped',performance.now()]);return}return upload.apply(this,a)}
if(mode==='cpu')window.WebGL2RenderingContext=undefined
let seen=new WeakMap(),get=gl.getUniformLocation,set=gl.uniform4f;
gl.getUniformLocation=function(...args){let l=get.apply(this,args);if(l)seen.set(l,args[1]);return l}
gl.uniform4f=function(l,...args){if(['face','eyelid','head','torso','tail','expression','wear'].includes(seen.get(l)))window['m'+seen.get(l)]=args.map(v=>+v.toFixed(4));return set.call(this,l,...args)}
let last='',prev=0;function sample(t){
 let m=document.querySelector('.mascot'),button=document.querySelector('.opening-cue button,.stage-talk button'),label=button?.ariaLabel||button?.innerText,el=m?.querySelector('canvas,img');
 let s=[label,m?.ariaLabel,m?.dataset.wardrobe,el?.tagName,el?.src?.split('/').pop()?.slice(0,36)].join('|')
 if(s!==last)eventsLog.push([last=s,performance.now()])
 if(recording&&el&&el.width!==36&&t-prev>=93&&framesLog.length<180){prev=t;let c=document.createElement('canvas');c.width=c.height=320;try{c.getContext('2d').drawImage(el,0,0,320,320);let lip=m.querySelector('canvas[aria-hidden]');if(lip)c.getContext('2d').drawImage(lip,177*320/384,176*320/384,30,26*320/384);
 framesLog.push([performance.now(),label,c.toDataURL(),lip?'strip':el.tagName==='IMG'?'poster':window.mface,m.ariaLabel,m.dataset.wardrobe,window.mhead,window.mtorso,window.meyelid,window.mtail,window.mexpression,window.mwear,window.mark])}catch{}}
 requestAnimationFrame(sample)}requestAnimationFrame(sample)
""")
def tap(t):
 print("tap",t)
 btn=p.get_by_text(t,exact=True).first
 btn.tap(timeout=40000)

def snap(t):p.screenshot(path=tag+t+'.png')
def save(x):
 frames=p.evaluate('()=>{recording=false;return framesLog.splice(0)}')
 print(x,len(frames),p.evaluate('eventsLog.slice(-5)'))
 for i,(t,l,d,*_) in enumerate(frames):
  open(f'{tag}{x}{i:02}.png','wb').write(base64.b64decode(d.split(',')[1]))
 json.dump([f[:2]+f[3:] for f in frames],open(tag+x+'.json','w'),ensure_ascii=False)
p.add_init_script("""localStorage.setItem("rehearsal-lab/v1",JSON.stringify({flags:{'measurement:v1':true},lastGreetDate:new Date().toLocaleDateString('sv-SE'),settings:{useCamera:true,voiceOn:true,useStt:false,saveVideo:false}}))""")
print(p.goto('http://127.0.0.1:4173/').headers.get('x-rehearsal-build'))
def record():
 p.evaluate('()=>{framesLog=[];recording=true;eventsLog=[]}')
def verify(name):
 p.wait_for_function("""()=>eventsLog.some(x=>x[0].startsWith('읽기 멈추기'))&&document.querySelector('.mascot')?.ariaLabel==='용순이, 기본'&&['피드백 듣기','코칭 한마디 듣기','다시 듣기'].includes(document.querySelector('.opening-cue button,.stage-talk button')?.innerText.trim())""")
 p.wait_for_timeout(3350)
 assert p.locator('.mascot').first.get_attribute('aria-label')=='용순이, 기본'
 json.dump(p.evaluate('eventsLog'),open(tag+name+'events.json','w'),ensure_ascii=False)
 save(name);snap(name+'done')
def prep(name,audience,wardrobe):
 tap(audience)
 p.locator('.opening-cue [data-wardrobe="'+wardrobe+'"]').wait_for()
 p.locator(".mascot-rig canvas").first.wait_for()
 record()
 tap('코칭 한마디 듣기')
 verify(name)
def live(name,cam,wardrobe):
 tap('측정 시작' if cam else '수동 연습')
 p.locator('.live-mascot [data-wardrobe="'+wardrobe+'"]').wait_for()
 p.locator(".mascot-rig canvas").first.wait_for()
 record()
 p.wait_for_timeout(1800)
 snap(name+'live')
 save(name+'listen')
 record(); tap('질문 받기')
 p.get_by_text('답변 끝',exact=True).wait_for()
 p.wait_for_timeout(3800); save(name+"question"); tap('답변 끝')
 record()
 tap('끝내기')
 if cam:
  verify(name+'report')
  tap('홈')
 else:
  tap('저장하지 않고 홈으로')
 p.locator('.stage').wait_for()

p.locator('.stage .mascot-rig canvas').wait_for()
record();p.locator('.stage-talk button').tap();verify('home')
tap('연습')
prep('review','학회 리뷰어','jacket')
live('review',True,'jacket')
tap('연습')
live('advisor',False,'labcoat')
print('PASS')
b.close()
