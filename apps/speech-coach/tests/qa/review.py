"""Exercise a disposable browser profile on the local preview only."""
from playwright.sync_api import sync_playwright
host='http://127.0.0.1:4173/'
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(viewport={'width':375,'height':812},is_mobile=True,has_touch=True,locale='ko-KR',reduced_motion='reduce')
 p.set_default_timeout(40000)
 errors=[];requests=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:requests.append(r.url) if '/api/tts' in r.url or not r.url.startswith((host,'data:','blob:')) else None)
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
 p.get_by_role('button',name='목소리 듣기',exact=True).tap();tap('자막만 보기')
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
 tap('다음 · 청중 고르기');tap('학회 리뷰어')
 p.locator('.opening-cue .mascot[data-wardrobe="jacket"]').wait_for()
 assert not p.locator('#device-choices').is_checked()
 tap('기기 없이');p.locator('.live').wait_for()
 p.evaluate('window.delta=122000')
 tap('끝내기');tap('수동 기록 저장')
 p.get_by_text('수동 연습 1회',exact=True).wait_for()
 assert len(data()['manualLog'])==1 and data()['habit']['bestStreak']==1 and not data()['sessions']
 print('manual streak PASS')
 tap('팁북')
 p.locator('#c-D-FILLER summary').tap()
 p.wait_for_url('**/#tips/D-FILLER')
 p.reload()
 p.locator('#c-D-FILLER[open]').wait_for()
 assert '분당 4회 이하' in p.locator('#c-D-FILLER').inner_text()
 print('tip link PASS')
 tap('홈');p.get_by_role('button',name='목소리 듣기',exact=True).tap()
 assert not requests,requests
 with p.expect_response(lambda r:'/api/tts' in r.url and r.request.method=='POST') as res:tap('동의하고 켜기')
 print('TTS after opt-in',res.value.status)
 assert res.value.ok and data()['settings']['voiceOn']
 assert not errors,errors
 print('PASS')
 b.close()
