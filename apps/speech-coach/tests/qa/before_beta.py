"""Disposable profile. All PC review requests are intercepted, including preflight."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
base='http://127.0.0.1:4173/'
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':375,'height':812},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='ko-KR')
 p.set_default_timeout(30000)
 posts=[];errors=[];tts=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:tts.append(r.url) if '/api/tts' in r.url and r.method=='POST' else None)
 def fake(r):
  if r.request.method=='POST':posts.append((r.request.url,len(r.request.post_data_buffer)))
  r.fulfill(status=200,json=[])
 p.route("https://review.invalid/**",fake)
 def tap(t):p.get_by_text(t,exact=True).first.tap()
 def data():return p.evaluate("JSON.parse(localStorage.getItem('rehearsal-lab/v1'))")
 def goto(path):p.goto(base+path);p.locator('h1').first.wait_for()
 def focus(t):
  p.wait_for_function("t=>document.activeElement?.tagName==='H1' && document.activeElement.innerText.trim()===t",arg=t)
  assert p.locator("main").evaluate("m=>m.scrollTop")==0
 if sys.argv[1]=='routes':
  goto('#unknown');p.wait_for_url('**/#home');focus('리허설 랩')
  p.evaluate("location.hash='tips/INVALID'");p.wait_for_url('**/#tips');focus('팁북')
  for t in ['기록','설정','연습']:
   tap(t);focus('연습 준비' if t=='연습' else t)
  print('fallback and focus PASS')
  tap('측정 방식 선택');p.locator('dialog').wait_for();p.screenshot(path='choose.png')
  tap('취소');assert not data()['flags'].get('measurement:v1')
  assert not tts
  tap('측정 방식 선택');tap('마이크만으로 시작');p.locator('.live').wait_for()
  assert not data()['settings']['useCamera'] and not data()['settings']['useStt']
  dialogs=[]
  def answer(d):
   dialogs.append(d.type)
   if len(dialogs)==1:d.dismiss()
   else:d.accept()
  p.on('dialog',answer)
  p.evaluate('history.back()');p.wait_for_timeout(650)
  assert dialogs==['confirm'] and p.locator('.live').is_visible(),dialogs
  p.evaluate('history.back()');p.locator('.missing-metrics').wait_for()
  assert len(dialogs)==2 and len(data()['sessions'])==1 and not tts,dialogs
  p.locator('.missing-metrics').screenshot(path='missing.png')
  print('decline, local, Back cancel and save PASS')
  tap('다음 연습 측정 선택');tap('전체 코칭으로 시작 · 외부 전송 동의')
  p.locator('.live').wait_for()
  assert data()['settings']['useStt'] and data()['settings']['useCamera']
  tap('끝내기');p.locator('.screen-report').wait_for()
  tap('다시 연습');tap('측정 시작');p.locator('.live').wait_for()
  assert not p.locator('dialog').count()
  tap('끝내기');p.locator('.screen-report').wait_for()
  print('full and remembered PASS')
 if sys.argv[1]=='pc':
  # Seed this disposable origin before the app starts. Its greeting also writes to storage.
  assert p.goto(base+'privacy/').status==200
  p.evaluate("""async()=>{
    const key='rehearsal-lab/v1', d={settings:{}};
    d.prepMemo='보관할 메모';d.settings.bridgeUrl='https://review.invalid/'+'a'.repeat(90);
    d.sessions=[{id:'demo',date:'2026-06-12',summary:{durationSec:180,syllablesPerMin:null},topic:'핵심어'.repeat(24),qa:[],timeline:[],findings:[],video:{key:'demo',mime:'video/webm',bytes:1500,parts:2}}];
    localStorage.setItem(key,JSON.stringify(d));
    await new Promise((ok,fail)=>{let r=indexedDB.open('rehearsal-lab-video',1);r.onupgradeneeded=()=>r.result.createObjectStore('videos');r.onsuccess=()=>{let db=r.result,t=db.transaction('videos','readwrite'),file=new Blob(['a'.repeat(750)],{type:'video/webm'});t.objectStore('videos').put({blob:file,more:[file],meta:d.sessions[0].video},'demo');t.oncomplete=()=>{db.close();ok()}};r.onerror=fail})
  }""")
  goto('#home');tap('기록')
  assert data()['sessions'][0]['id']=='demo' and data()['settings']['bridgeUrl'].startswith('https://review.invalid/')
  tap('다음날 피드백 · 파일 관리');tap('피드백 받기')
  d=p.locator('dialog');d.wait_for()
  assert '1,500' in d.inner_text() and '얼굴' in d.inner_text() and '목소리' in d.inner_text() and 'review.invalid' in d.inner_text()
  assert p.evaluate('document.activeElement.innerText')=='취소'
  p.screenshot(path='pc.png')
  p.evaluate("document.documentElement.style.fontSize='200%'");assert d.evaluate('m=>m.scrollWidth<=m.clientWidth');p.evaluate("document.documentElement.style.fontSize=''")
  tap('취소');assert not posts
  tap('피드백 받기');d.wait_for();p.keyboard.press('Escape');d.wait_for(state='detached');assert not posts
  tap('피드백 받기');tap('원본 포함 전송');p.get_by_text('PC 리뷰 서버로 보냈어요.',exact=True).wait_for()
  assert len(posts)==3 and [n for u,n in posts[1:]]==[750,750],posts
  print('transfer PASS',len(posts))
  tap('연습');tap('수동 연습');p.locator('.live').wait_for();tap('준비 메모');p.get_by_text('보관할 메모',exact=True).wait_for()
  tap('끝내기');tap('저장하지 않고 홈으로');tap('설정');tap('저장·Drive');p.wait_for_timeout(600);p.get_by_text('기기 데이터 삭제',exact=True).scroll_into_view_if_needed();p.wait_for_timeout(400);tap('기기 데이터 삭제');p.get_by_text('모두 지우기',exact=True).scroll_into_view_if_needed();p.wait_for_timeout(600);tap('모두 지우기');p.wait_for_timeout(800);tap('영구 삭제')
  p.wait_for_function("()=>!JSON.parse(localStorage.getItem('rehearsal-lab/v1'))?.prepMemo")
  print('memo read and erase PASS')
 if sys.argv[1]=='dom':
  goto('#home')
  def check(label):
   empty=p.evaluate("""()=>Array.from(document.querySelectorAll('h1,h2,h3,h4,button')).filter(x=>!x.textContent.trim()&&!x.getAttribute('aria-label')&&!x.getAttribute('aria-labelledby')).map(x=>x.outerHTML.slice(0,160))""")
   assert not empty,empty
   print(label,'empty 0')
  check('home')
  tap('오늘 연습 시작')
  p.locator('.quick input').first.fill('테스트')
  tap('다음 · 청중 고르기');check('audiences')
  tap('주제 수정');tap('닫기');check('returning')
  tap('설정');tap('저장·Drive');p.wait_for_timeout(600);check('collapsed')
  tap('기기 데이터 삭제');check('open')
  p.set_viewport_size(dict(width=320,height=680))
  p.evaluate("""()=>{document.documentElement.style.fontSize='200%';document.querySelector('.drive-panel').insertAdjacentHTML('beforeend','<ul class="cloud-items"><li><strong>녹화<span class="drive-filename">'+'abcdefghijk'.repeat(33)+'.webm</span></strong></li></ul>')}""")
  assert p.locator('.drive-filename').evaluate('e=>e.clientWidth>0&&e.scrollWidth<=e.clientWidth')
  assert p.locator('.settings-scroll').evaluate('e=>e.scrollWidth<=e.clientWidth')
  tap('연습');p.get_by_placeholder('예: 운영 시간, 좌석, 예약').fill('핵심어'*100)
  assert p.locator('main').evaluate('e=>e.scrollWidth<=e.clientWidth')
  print('long strings PASS')
 if sys.argv[1]=='size':
  goto('#settings')
  for width in [320,360,375]:
   p.set_viewport_size(dict(width=width,height=680))
   for zoom in [100,200]:
    p.evaluate("z=>document.documentElement.style.fontSize=z+'%'",zoom)
    for x in range(8):
     button=p.locator('.pref-groups button').nth(x)
     button.scroll_into_view_if_needed();p.wait_for_timeout(180);button.tap();p.wait_for_timeout(280)
     result=p.evaluate("""()=>{let box=document.querySelector('.settings-scroll'),panel=document.querySelector('#prefs'),s=box.getBoundingClientRect(),r=panel.getBoundingClientRect();return [Math.round(s.bottom-r.top),box.scrollWidth-box.clientWidth,document.activeElement===panel,panel.ariaLabel]}""")
     print(width,zoom,x,result)
     assert result[0]>100 and result[1]==0 and result[2],result
     assert button.evaluate("""b=>{let r=b.getBoundingClientRect(),box=b.closest('.settings-scroll').getBoundingClientRect();return b.ariaPressed==='true'&&r.top>=box.top&&r.bottom<=box.bottom&&b.scrollWidth<=b.clientWidth+1}"""),(width,zoom,x)
     if x==6:p.screenshot(path=f'group{width}x{zoom}.png')
    for name in ['기록','팁북','설정']:
     tap(name)
     p.evaluate('''()=>{for(const m of document.querySelectorAll('main,.settings-scroll'))m.scrollTop=m.scrollHeight}''')
     p.wait_for_timeout(180)
     gap=p.evaluate("""()=>document.querySelector('.tabbar').getBoundingClientRect().top-document.querySelector('.legal-links').getBoundingClientRect().bottom""")
     assert gap>=0,(name,width,gap)
     assert p.locator('.legal-links a').evaluate_all("""links=>links.length===2&&links.every(a=>{let r=a.getBoundingClientRect();return r.top>0&&a.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))})"""),(name,width,zoom)
     print('bottom',name,width,zoom,gap)
 assert not errors,errors
 print('PASS')
 b.close()
