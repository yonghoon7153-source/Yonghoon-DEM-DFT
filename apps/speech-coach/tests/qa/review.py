"""Exercise a disposable browser profile on the local preview only."""
import io,wave
from playwright.sync_api import sync_playwright
host='http://127.0.0.1:4173/'
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':375,'height':812},is_mobile=True,has_touch=True,locale='ko-KR',reduced_motion='reduce')
 p.set_default_timeout(40000)
 errors=[];requests=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 probes=[]
 def speech(route):
  if route.request.method=='GET':
   assert route.request.url==host+'api/tts' and not route.request.post_data
   probes.append('GET')
   if len(probes)==1:return route.fulfill(status=503,json={'ok':False,'code':'unconfigured'})
   return route.fulfill(status=200,json={'ok':True,'voice':'하은'})
  # Never synthesize real speech during regression tests.
  clip=io.BytesIO()
  with wave.open(clip,'wb') as audio:
   audio.setparams((1,2,16000,0,'NONE',''))
   audio.writeframes(bytes(16000))
  route.fulfill(status=200,content_type='audio/wav',body=clip.getvalue())
 p.route('**/api/tts*',speech)
 p.on('request',lambda r:requests.append(r.url) if r.method!='GET' or not r.url.startswith((host,'data:','blob:')) else None)
 p.add_init_script('const clock=performance.now.bind(performance);window.delta=0;performance.now=()=>clock()+window.delta;')
 def tap(label):p.get_by_text(label,exact=True).first.tap()
 def data():return p.evaluate("JSON.parse(localStorage.getItem('rehearsal-lab/v1'))")
 for path,code in [('privacy/',200),('terms/',200),('sitemap.xml',200),('404.html',200),('missing-review-path',404)]:
  assert p.request.get(host+path).status==code,path
 print('documents PASS')
 p.goto(host)
 p.locator('.stage canvas').wait_for()
 assert p.locator('.stage').bounding_box()['height']>250
 assert all(not data()['settings'][k] for k in ['useCamera','useStt','voiceOn'])
 assert p.locator('meta[name=description],meta[property="og:title"],meta[name="twitter:card"]').count()==3
 assert not probes and not requests
 p.get_by_role('button',name='목소리 듣기',exact=True).tap()
 p.get_by_text('연결 다시 확인',exact=True).wait_for()
 assert '사용할 수 없어요' in p.locator('dialog').inner_text()
 assert not p.get_by_text('동의하고 켜기').count() and probes==['GET']
 tap('자막만 보기')
 assert not data()['settings']['voiceOn']
 tap('오늘 연습 시작')
 tap('예시 리포트 보기');p.locator('.sample-report dl').wait_for()
 p.locator('.quick').screenshot(path='sample.png')
 assert not data()['sessions'] and not requests,requests
 print('private start, decline and sample PASS')
 tap('닫기');tap('연습')
 p.locator('details.prep-notes summary').tap()
 p.locator('.prep-notes textarea').fill('발표 준비 메모')
 p.reload()
 p.wait_for_function("JSON.parse(localStorage.getItem('rehearsal-lab/v1')).prepMemo==='발표 준비 메모'")
 assert p.locator('.prep-notes textarea').input_value()=='발표 준비 메모'
 print('memo PASS')
 tap('닫기');tap('오늘 연습 시작')
 p.locator('.quick input').fill('지역 공원 개선')
 assert not p.locator('.quick .seg button').count()
 tap('다음 · 청중 고르기')
 assert '이번 연습에만 적용' in p.locator('.quick').inner_text()
 tap('학회 리뷰어')
 p.locator('dialog').get_by_text('어떻게 연습할까요?',exact=True).wait_for()
 tap('취소')
 p.locator('.opening-cue .mascot[data-wardrobe="jacket"]').wait_for()
 assert '지역 공원 개선' in p.locator('.picked').inner_text() and not p.locator('.scenario').count()
 tap('바꾸기')
 assert not p.locator('#device-choices').is_checked()
 assert p.locator('.scenario input').input_value()=='지역 공원 개선'
 minutes=p.locator('.mission .meta').inner_text().split()[-1]
 tap('수동 연습');p.locator('.live').wait_for()
 assert p.locator('.time-goal').inner_text()=='목표 '+minutes
 p.evaluate('window.delta=122000')
 tap('끝내기');tap('수동 기록 저장')
 p.get_by_text('수동 연습 1회',exact=True).wait_for()
 assert len(data()['manualLog'])==1 and data()['habit']['bestStreak']==1 and not data()['sessions']
 assert '전체 1회' in p.locator('.ledger').inner_text() and '달력과 연속 일수에 포함' in p.locator('.ledger').inner_text()
 assert not p.locator('.ledger .empty').count()
 print('manual streak PASS')
 tap('팁북')
 p.locator('#c-D-FILLER summary').tap()
 p.wait_for_url('**/#tips/D-FILLER')
 p.reload()
 p.locator('#c-D-FILLER[open]').wait_for()
 assert '분당 4회 이하' in p.locator('#c-D-FILLER').inner_text()
 print('tip link PASS')
 tap('홈');p.get_by_role('button',name='목소리 듣기',exact=True).tap()
 p.get_by_text('동의하고 켜기',exact=True).wait_for()
 assert not requests and probes==['GET','GET'],(requests,probes)
 with p.expect_response(lambda r:'/api/tts' in r.url and r.request.method=='POST') as res:tap('동의하고 켜기')
 print('TTS after opt-in',res.value.status)
 assert res.value.ok and data()['settings']['voiceOn']
 assert not errors,errors
 print('PASS')
 b.close()
