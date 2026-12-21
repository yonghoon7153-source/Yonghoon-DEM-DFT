from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for k in ['old','new']:
  p=b.new_page(viewport={'width':390,'height':800},device_scale_factor=1.5,is_mobile=True,has_touch=True,locale='ko-KR')
  if k=='old':
   # Previously fingerprinted assets remain on the same server.
   p.route('http://127.0.0.1:4173/',lambda r:r.fulfill(path='old-dist/index.html',content_type='text/html'))
  p.add_init_script("""localStorage.setItem('rehearsal-lab/v1',JSON.stringify({lastGreetDate:new Date().toLocaleDateString('sv-SE'),settings:{voiceOn:true}}));
  window.times=[];const gl=WebGL2RenderingContext.prototype,draw=gl.drawElements;gl.drawElements=function(...xs){times.push(performance.now());return draw.apply(this,xs)}""")
  p.goto('http://127.0.0.1:4173/')
  p.locator('.stage .mascot-rig canvas').wait_for()
  p.wait_for_timeout(1500)
  p.evaluate('times=[]')
  p.wait_for_timeout(8000)
  print(k,p.evaluate('''[times.length,1000*(times.length-1)/(times.at(-1)-times[0]),document.querySelector(".mascot-rig canvas").width]'''))
  p.close()
 b.close()
