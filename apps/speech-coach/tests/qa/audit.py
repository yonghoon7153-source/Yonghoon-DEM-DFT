from playwright.sync_api import sync_playwright
import json,sys
tag=sys.argv[1]
with sync_playwright() as w:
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
  p.wait_for_timeout(800)
  p.screenshot(path=tag+k+'.png')
  a=p.evaluate("""async()=>{const a=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return a.violations.map(x=>[x.id,x.nodes.map(n=>[n.target,n.failureSummary])])}""")
  results[k]=a
  print(k,[(x,len(ns),ns[0][0]) for x,ns in a],flush=True)
  json.dump(results,open(tag+'axe.json','w'),ensure_ascii=False)
 check('home')
 for k,label in [('history','기록'),('tips','팁북'),('settings','설정'),('prep','연습')]:
  tap(label);check(k)
 tap('학회 리뷰어');tap('측정 시작')
 p.locator('.live').wait_for()
 check('live');tap('끝내기');p.locator('.screen-report').wait_for();check('report')
 b.close()
