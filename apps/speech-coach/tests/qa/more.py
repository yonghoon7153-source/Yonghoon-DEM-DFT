from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,reduced_motion='reduce')
 p.set_default_timeout(18000)
 p.add_init_script("""localStorage.setItem('rehearsal-lab/v1',JSON.stringify({flags:{'measurement:v1':true},lastGreetDate:new Date().toLocaleDateString('sv-SE'),settings:{voiceOn:true,useStt:false,saveVideo:false}}))""")
 print(p.goto('http://127.0.0.1:4173/').headers.get('x-rehearsal-build'))
 def tap(t):p.get_by_text(t,exact=True).first.tap()
 p.locator('.stage-talk button').first.wait_for();p.wait_for_timeout(700)
 p.keyboard.press('Tab')
 print(p.evaluate('[document.activeElement.tagName,getComputedStyle(document.activeElement).outline]'))
 tap('설정');p.get_by_label('설정 찾기').fill('카메라')
 p.wait_for_timeout(350);assert '카메라' in p.locator('main').inner_text()
 p.screenshot(path='search.png')
 tap('팁북');p.get_by_label('팁 검색').fill('속도');p.get_by_text('검색 결과',exact=False).first.wait_for()
 tap('검색 지우기')
 p.locator('.tip-cats button').nth(1).tap()
 assert p.locator('.tips li').count()>0
 print('search PASS')
 tap('연습');p.get_by_placeholder('예: 동네',exact=False).fill('키보드 접근성')
 tap('집중');tap('측정 시작');p.locator('.live').wait_for()
 tap('끝내기');p.locator('.screen-report').wait_for()
 tap('기록');p.locator('#practice-ledger .link').first.tap()
 p.locator('.screen-report').wait_for()
 tap('다시 연습')
 assert p.get_by_placeholder('예: 동네',exact=False).input_value()=='키보드 접근성'
 assert p.get_by_text('집중',exact=True).get_attribute('aria-pressed')=='true'
 print('replay PASS')
 b.close()
