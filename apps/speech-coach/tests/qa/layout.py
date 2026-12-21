from playwright.sync_api import sync_playwright
import json,sys
tag=sys.argv[1]
w=sync_playwright().start()
if True:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':390,'height':800},is_mobile=True,has_touch=True,locale='ko-KR',reduced_motion='reduce')
 p.set_default_timeout(35000)
 p.on('pageerror',lambda e:print("ERROR",str(e)[:140]))
 p.add_init_script("""localStorage.setItem('rehearsal-lab/v1',JSON.stringify({flags:{'measurement:v1':true},settings:{voiceOn:false,useStt:false,saveVideo:false}}))""")
 p.goto('http://127.0.0.1:4173/')
 p.add_script_tag(path='node_modules/axe-core/axe.min.js')
 def tap(t):p.get_by_text(t,exact=True).first.tap()
 results={}
def check(k):
 p.wait_for_timeout(650)
 for w in [320,390,430]:
  p.set_viewport_size({'width':w,'height':760})
  for zoom in [100,200]:
   p.evaluate("x=>document.documentElement.style.fontSize=x+'%'",zoom)
   p.wait_for_timeout(150)
   a=p.evaluate("""()=>{let controls=[...document.querySelectorAll('button,a[href],input,textarea,select,summary,[tabindex="0"]')].filter(e=>e.getClientRects().length&&!e.disabled);let small=[],clip=[];
   for(let e of controls){let r=e.getBoundingClientRect();if(e.labels?.[0]){let z=e.labels[0].getBoundingClientRect();if(z.height>r.height&&z.width>r.width)r=z}
   let id=[e.className||e.tagName,(e.innerText||e.ariaLabel||'').slice(0,8),Math.round(r.width),Math.round(r.height)];if(r.width<43.95||r.height<43.95)small.push(id);if(r.right>innerWidth+1||r.left<-1||e.scrollWidth>e.clientWidth+4&&e.tagName!=='INPUT')clip.push(id)}
   return [controls.length,small,clip,document.body.scrollWidth]}""")
   results[k+str(w)+'-'+str(zoom)]=a
   print(k,w,zoom,a[0],len(a[1]),len(a[2]),a[3],str(a[1][:4] if zoom==100 else a[2][:4]) if w==320 else '')
   if w==320 and zoom==200:p.screenshot(path='large'+k+'.png')
  p.evaluate("document.documentElement.style.fontSize=''")
 json.dump(results,open('layout.json','w'),ensure_ascii=False)
if True:
 check('home')
 for k,label in [('history','기록'),('tips','팁북'),('settings','설정'),('prep','연습')]:
  tap(label);check(k)
 tap('학회 리뷰어');tap('측정 시작')
 p.locator('.live').wait_for()
 check('live');tap('끝내기');p.locator('.screen-report').wait_for();check('report')
 b.close()
assert len(results)==42
for name,(tested,small,over,width) in results.items():
 assert tested>0 and not small and not over and width==int(name.split('-')[0][-3:]),name
