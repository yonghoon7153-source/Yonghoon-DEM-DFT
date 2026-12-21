from playwright.sync_api import sync_playwright
import json
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':390,'height':800},is_mobile=True,has_touch=True,locale='ko-KR',reduced_motion='reduce')
 p.set_default_timeout(30000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.add_init_script("""localStorage.setItem('rehearsal-lab/v1',JSON.stringify({flags:{'measurement:v1':true},lastGreetDate:new Date().toLocaleDateString('sv-SE'),settings:{useCamera:false,voiceOn:false,useStt:true,saveVideo:false}}));
  const clock=performance.now.bind(performance);window.offset=0;performance.now=()=>clock()+offset;
  window.sampleCount=0;AnalyserNode.prototype.getFloatTimeDomainData=a=>{sampleCount++;a.fill(.12)}
  window.SpeechRecognition=class {start(){window.mock=this} stop(){}};
  """)
 print(p.goto('http://127.0.0.1:4173/').headers.get('x-rehearsal-build'))
 def tap(t):p.get_by_text(t,exact=True).first.tap()
 tap('오늘 연습 시작')
 p.locator('.quick input').fill('도서관 좌석 개선');p.locator('.quick').screenshot(path='step.png')
 tap("다음 · 청중 고르기")
 tap('학회 리뷰어');tap('수동 연습 · 기기 없이 시간과 질문만');p.locator('.live').wait_for();tap('끝내기');tap('저장하지 않고 홈으로')
 print('first PASS')
 tap('연습');p.get_by_placeholder('예: 동네',exact=False).fill('도서관 좌석 개선')
 p.get_by_placeholder('예: 운영',exact=False).fill('좌석,개선')
 for i,(text,confidence) in enumerate([('음 좌석',.91),('좌석 개선',.98),('음 '*10,.35),('가'*200,None)]):
  if i:tap('다시 연습')
  tap('측정 시작');p.locator('.live').wait_for()
  p.wait_for_function('()=>window.sampleCount>=16');p.evaluate('window.sampleCount=0')
  # 말속도는 말한 시간으로 나눈다. 시계를 한 번에 넘기면 '측정 부족'이 되므로 0.4초씩 보낸다.
  p.evaluate("""async([t,text,c])=>{const start=performance.now();for(let s=.4;s<=t;s+=.4){let n=window.sampleCount;window.offset+=start+s*1000-performance.now();while(window.sampleCount===n)await new Promise(r=>setTimeout(r,20))}let r=[c==null?{transcript:text}:{transcript:text,confidence:c}];r.isFinal=true;window.mock.onresult({results:[r],resultIndex:0})}""",[20-i*2,text,confidence])
  if i>1:
   p.get_by_text('받아쓰기가 맞나요?',exact=False).first.wait_for()
   p.wait_for_timeout(1050)
   assert not p.locator('.nudge').count()
   p.screenshot(path='uncertain.png')
  tap('끝내기');p.locator('.compare table').wait_for()
  p.wait_for_timeout(400)
  data=p.evaluate("JSON.parse(localStorage.getItem('rehearsal-lab/v1')).sessions.map(x=>x.summary)")
  rows=p.locator('.compare tbody tr').evaluate_all('rs=>rs.map(r=>[...r.cells].slice(1).map(c=>c.innerText))')
  print(i,rows)
  for j,key in enumerate(['syllablesPerMin','fillersPerMin','keywordHitPct','durationSec']):
   assert rows[j][1]==('미측정' if data[-1][key] is None else str(data[-1][key]))
   if i:assert rows[j][0]==('미측정' if data[-2][key] is None else str(data[-2][key]))
  if i==1:
   assert rows[1][1]=='0' and rows[2][:2]==['50','100']
   p.locator('.compare').screenshot(path='comparison.png')
  if i>1:assert all(row[1]=='미측정' for row in rows[:3])
 assert not errors,errors
 print('PASS')
 b.close()
