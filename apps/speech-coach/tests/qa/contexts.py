from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 # 연습 중에는 짧은 한 줄만 뜬다. 1단계 문장(src/data/yongsuni.ts 의 live_*)에 들어 있는 말로 가른다.
 for k,sec,words,expected in [('fast',22,'가'*150,('한 박자만','천천히','숨 한 번')),('filler',22,'음 '*7,('군말','‘음’','잠깐')),('keyword',111,'도서관',('좌석',)),('close',162,'도서관',('마지막','결론','정리')),('good',22,'가'*110,('그대로','속도 좋아요','편해요'))]:
  p=b.new_page(viewport={'width':390,'height':800},is_mobile=True,has_touch=True,locale='ko-KR',reduced_motion='reduce')
  p.set_default_timeout(18000)
  p.on('pageerror',lambda e:print('ERROR',e))
  p.add_init_script("""localStorage.setItem('rehearsal-lab/v1',JSON.stringify({flags:{'measurement:v1':true},lastGreetDate:new Date().toLocaleDateString('sv-SE'),settings:{useCamera:false,voiceOn:false,useStt:true,saveVideo:false}}));
  const clock=performance.now.bind(performance);window.offset=0;performance.now=()=>clock()+offset;
  window.ticks=0;AnalyserNode.prototype.getFloatTimeDomainData=a=>{ticks++;a.fill(.12)}
  window.SpeechRecognition=class {start(){window.mock=this} stop(){}};
  """)
  p.goto('http://127.0.0.1:4173/')
  def tap(t):p.get_by_text(t,exact=True).first.tap()
  tap('연습')
  p.get_by_placeholder('예: 운영',exact=False).fill('좌석')
  tap('측정 시작');p.locator('.live').wait_for()
  # 말속도와 군말은 말한 시간으로 나눈다. 시계를 한 번에 넘기면 말한 시간이 쌓이지 않아 마지막 20초는 0.4초씩 보낸다.
  p.evaluate("""async([t,text])=>{const start=performance.now();for(let s=Math.max(.4,t-22);s<=t;s+=.4){let n=window.ticks;window.offset+=start+s*1000-performance.now();while(window.ticks===n)await new Promise(r=>setTimeout(r,20))}
  let r=[{transcript:text,confidence:.95}];r.isFinal=true;window.mock.onresult({results:[r],resultIndex:0})}""",[sec,words])
  cue=p.locator('.nudge')
  try:
   cue.wait_for(timeout=14000)
   assert any(x in cue.inner_text() for x in expected),cue.inner_text()
   p.screenshot(path=k+'.png')
   print('PASS',k,cue.inner_text(),p.locator('.mascot').first.get_attribute('aria-label'))
  except Exception as e:print('FAIL',k,str(e)[:170]);raise
  p.close()
 b.close()
