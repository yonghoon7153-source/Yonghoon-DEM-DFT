from playwright.sync_api import sync_playwright
import sys,json,time
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for i in range(3):
  p=b.new_page(viewport={'width':390,'height':800},device_scale_factor=1.5,is_mobile=True,has_touch=True,locale='ko-KR')
  p.add_init_script("""localStorage.setItem('rehearsal-lab/v1',JSON.stringify({lastGreetDate:new Date().toLocaleDateString('sv-SE'),settings:{voiceOn:true}}));let start=AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start=function(...args){if(this.buffer?.duration>.1&&!window.audio)window.audio=performance.now();return start.apply(this,args)};document.addEventListener('click',()=>window.hit=performance.now(),true);""")
  p.goto('http://127.0.0.1:4173/',wait_until='domcontentloaded')
  p.locator('.stage .mascot-rig canvas').wait_for(timeout=80000)
  data=p.evaluate("""async()=>{let ready=performance.now(),a=[],last=0;for(let i=0;i<34;i++){await new Promise(requestAnimationFrame);let t=performance.now();if(i>=4)a.push(t-last);last=t}return [performance.getEntriesByName('first-contentful-paint')[0]?.startTime,ready,30000/a.reduce((x,y)=>x+y),performance.getEntriesByType('resource').reduce((a,b)=>a+b.transferSize,0)]}""")
  p.locator('.stage-talk button').first.tap()
  p.wait_for_function('()=>window.audio>0',timeout=35000)
  print(i,data,p.evaluate('audio-hit'),flush=True)
  p.close()
 b.close()
